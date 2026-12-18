// Applies PostgreSQL migrations in order, one transaction per migration.
// The whole call runs under a session-level advisory lock so concurrent calls
// are serialized against the same database.

// @ts-ignore -- pg is provided by the runner; the ignore keeps strict tsc happy if its typings are absent.
import pg from 'pg';

export interface Migration {
  id: string;
  sql: string;
}

interface QueryResult {
  rows: { id: string }[];
}

interface PgClient {
  connect(): Promise<void>;
  query(text: string, values?: unknown[]): Promise<QueryResult>;
  end(): Promise<void>;
}

type PgClientCtor = new (config: { connectionString: string }) => PgClient;

const ClientCtor: PgClientCtor = (pg as unknown as { Client: PgClientCtor }).Client;

// Fixed key for the advisory lock that serializes migrate calls on one database.
const LOCK_KEY = '728391465';

function errorMessage(err: unknown): string {
  return err instanceof Error ? err.message : String(err);
}

async function applyOne(client: PgClient, migration: Migration): Promise<void> {
  await client.query('BEGIN');
  try {
    // Simple query protocol: a migration may contain several statements.
    await client.query(migration.sql);
    await client.query('INSERT INTO schema_migrations (id) VALUES ($1)', [migration.id]);
    await client.query('COMMIT');
  } catch (err) {
    try {
      await client.query('ROLLBACK');
    } catch {
      // The original failure is reported below; a rollback failure is secondary.
    }
    throw new Error(`migration "${migration.id}" failed: ${errorMessage(err)}`);
  }
}

export async function migrate(databaseUrl: string, migrations: Migration[]): Promise<string[]> {
  const client = new ClientCtor({ connectionString: databaseUrl });
  await client.connect();
  try {
    await client.query(`SELECT pg_advisory_lock(${LOCK_KEY})`);
    try {
      await client.query('CREATE TABLE IF NOT EXISTS schema_migrations (id text PRIMARY KEY)');
      const existing = await client.query('SELECT id FROM schema_migrations');
      const applied = new Set<string>(existing.rows.map((r) => r.id));
      const appliedNow: string[] = [];
      for (const migration of migrations) {
        if (applied.has(migration.id)) {
          continue;
        }
        await applyOne(client, migration);
        applied.add(migration.id);
        appliedNow.push(migration.id);
      }
      return appliedNow;
    } finally {
      await client.query(`SELECT pg_advisory_unlock(${LOCK_KEY})`);
    }
  } finally {
    await client.end();
  }
}
