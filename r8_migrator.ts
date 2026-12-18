import pg from 'pg';

export interface Migration {
  id: string;
  sql: string;
}

// Session-level advisory lock key shared by all migrate() calls on a database.
const MIGRATION_LOCK_KEY = 727274;

function errorMessage(err: unknown): string {
  if (err instanceof Error) {
    return err.message;
  }
  return String(err);
}

export async function migrate(databaseUrl: string, migrations: Migration[]): Promise<string[]> {
  const client = new pg.Client({ connectionString: databaseUrl });
  let connected = false;
  let locked = false;
  const appliedNow: string[] = [];

  try {
    await client.connect();
    connected = true;

    // Serialize concurrent migrate() calls on this database. The lock is held
    // for the whole call, so table creation and the applied-set read happen
    // with no other migrator running.
    await client.query('SELECT pg_advisory_lock($1)', [MIGRATION_LOCK_KEY]);
    locked = true;

    await client.query(
      'CREATE TABLE IF NOT EXISTS schema_migrations (id text PRIMARY KEY)'
    );

    const existing = await client.query('SELECT id FROM schema_migrations');
    const applied = new Set<string>(
      (existing.rows as Array<{ id: string }>).map((r) => r.id)
    );

    for (const migration of migrations) {
      if (applied.has(migration.id)) {
        continue;
      }
      try {
        await client.query('BEGIN');
        // Parameterless simple-protocol query: allows several statements in one sql string.
        await client.query(migration.sql);
        await client.query('INSERT INTO schema_migrations (id) VALUES ($1)', [migration.id]);
        await client.query('COMMIT');
      } catch (err) {
        try {
          await client.query('ROLLBACK');
        } catch {
          // ignore rollback failure; the original error is what matters
        }
        throw new Error(
          `migration '${migration.id}' failed: ${errorMessage(err)}`
        );
      }
      applied.add(migration.id);
      appliedNow.push(migration.id);
    }

    return appliedNow;
  } finally {
    if (connected) {
      if (locked) {
        try {
          await client.query('SELECT pg_advisory_unlock($1)', [MIGRATION_LOCK_KEY]);
        } catch {
          // the connection close below releases session locks anyway
        }
      }
      try {
        await client.end();
      } catch {
        // nothing more to do
      }
    }
  }
}
