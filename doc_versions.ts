import pg from 'pg';

const { Pool } = pg;

export class VersionConflict extends Error {
  current: number;

  constructor(message: string, current: number) {
    super(message);
    this.name = 'VersionConflict';
    this.current = current;
  }
}

function codePointLength(s: string): number {
  let n = 0;
  for (const _ch of s) {
    n++;
  }
  return n;
}

export class DocStore {
  private pool: pg.Pool;

  constructor(databaseUrl: string) {
    this.pool = new Pool({ connectionString: databaseUrl, max: 5 });
  }

  async init(): Promise<void> {
    await this.pool.query(
      'CREATE TABLE IF NOT EXISTS doc_store_docs (doc_id TEXT PRIMARY KEY, latest INTEGER NOT NULL)'
    );
    await this.pool.query(
      'CREATE TABLE IF NOT EXISTS doc_store_versions (' +
        'doc_id TEXT NOT NULL, ' +
        'version INTEGER NOT NULL, ' +
        'content TEXT NOT NULL, ' +
        'len INTEGER NOT NULL, ' +
        'PRIMARY KEY (doc_id, version))'
    );
  }

  private async tx<T>(fn: (c: pg.PoolClient) => Promise<T>): Promise<T> {
    const c = await this.pool.connect();
    try {
      await c.query('BEGIN');
      try {
        const result = await fn(c);
        await c.query('COMMIT');
        return result;
      } catch (e) {
        await c.query('ROLLBACK');
        throw e;
      }
    } finally {
      c.release();
    }
  }

  async save(docId: string, content: string, expectedVersion: number): Promise<number> {
    return this.tx(async (c) => {
      await c.query(
        'INSERT INTO doc_store_docs (doc_id, latest) VALUES ($1, 0) ON CONFLICT DO NOTHING',
        [docId]
      );
      const r = await c.query<{ latest: number }>(
        'SELECT latest FROM doc_store_docs WHERE doc_id = $1 FOR UPDATE',
        [docId]
      );
      const latest = r.rows.length > 0 ? r.rows[0].latest : 0;
      if (latest !== expectedVersion) {
        throw new VersionConflict(
          `expected version ${expectedVersion} but latest is ${latest}`,
          latest
        );
      }
      const next = latest + 1;
      await c.query(
        'INSERT INTO doc_store_versions (doc_id, version, content, len) VALUES ($1, $2, $3, $4)',
        [docId, next, content, codePointLength(content)]
      );
      await c.query('UPDATE doc_store_docs SET latest = $2 WHERE doc_id = $1', [docId, next]);
      return next;
    });
  }

  async get(
    docId: string,
    version?: number
  ): Promise<{ version: number; content: string } | null> {
    let res: pg.QueryResult<{ version: number; content: string }>;
    if (version === undefined) {
      res = await this.pool.query<{ version: number; content: string }>(
        'SELECT version, content FROM doc_store_versions WHERE doc_id = $1 ORDER BY version DESC LIMIT 1',
        [docId]
      );
    } else {
      res = await this.pool.query<{ version: number; content: string }>(
        'SELECT version, content FROM doc_store_versions WHERE doc_id = $1 AND version = $2',
        [docId, version]
      );
    }
    if (res.rows.length === 0) {
      return null;
    }
    return { version: res.rows[0].version, content: res.rows[0].content };
  }

  async history(docId: string): Promise<{ version: number; length: number }[]> {
    const res = await this.pool.query<{ version: number; len: number }>(
      'SELECT version, len FROM doc_store_versions WHERE doc_id = $1 ORDER BY version ASC',
      [docId]
    );
    return res.rows.map((row) => ({ version: row.version, length: row.len }));
  }

  async revert(docId: string, toVersion: number, expectedVersion: number): Promise<number> {
    return this.tx(async (c) => {
      const d = await c.query<{ latest: number }>(
        'SELECT latest FROM doc_store_docs WHERE doc_id = $1 FOR UPDATE',
        [docId]
      );
      if (d.rows.length === 0) {
        throw new RangeError(`document ${docId} has no version ${toVersion}`);
      }
      const t = await c.query<{ content: string }>(
        'SELECT content FROM doc_store_versions WHERE doc_id = $1 AND version = $2',
        [docId, toVersion]
      );
      if (t.rows.length === 0) {
        throw new RangeError(`document ${docId} has no version ${toVersion}`);
      }
      const content = t.rows[0].content;
      const latest = d.rows[0].latest;
      if (latest !== expectedVersion) {
        throw new VersionConflict(
          `expected version ${expectedVersion} but latest is ${latest}`,
          latest
        );
      }
      const next = latest + 1;
      await c.query(
        'INSERT INTO doc_store_versions (doc_id, version, content, len) VALUES ($1, $2, $3, $4)',
        [docId, next, content, codePointLength(content)]
      );
      await c.query('UPDATE doc_store_docs SET latest = $2 WHERE doc_id = $1', [docId, next]);
      return next;
    });
  }

  async listDocs(prefix: string): Promise<{ docId: string; latest: number }[]> {
    const res = await this.pool.query<{ doc_id: string; latest: number }>(
      'SELECT doc_id, latest FROM doc_store_docs WHERE starts_with(doc_id, $1)',
      [prefix]
    );
    const out = res.rows.map((row) => ({ docId: row.doc_id, latest: row.latest }));
    out.sort((a, b) => (a.docId < b.docId ? -1 : a.docId > b.docId ? 1 : 0));
    return out;
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
