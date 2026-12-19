import pg from 'pg';

export interface RankedPlayer {
  player: string;
  score: number;
  rank: number;
}

// All boards share one table; every row is keyed by (board, player), so boards never see each other's data.
// Ties are ordered by `seq`, a value drawn from a global sequence whenever a player's stored best is set
// (first submission or a strictly higher one). That makes "who reached this score first" depend on record
// order, not on wall-clock time.
const ENTRIES = 'score_board_entries';
const SEQ = 'score_board_seq';
const INIT_LOCK_KEY = 7305421;

function checkPlayer(player: unknown): string {
  if (typeof player !== 'string' || player.length === 0) {
    throw new RangeError('player must be a non-empty string');
  }
  return player;
}

function checkScore(score: unknown): number {
  if (typeof score !== 'number' || !Number.isSafeInteger(score) || score < 0) {
    throw new RangeError('score must be a non-negative safe integer');
  }
  return score;
}

function checkCount(n: unknown): number {
  if (typeof n !== 'number' || !Number.isSafeInteger(n) || n < 0) {
    throw new RangeError('n must be a non-negative safe integer');
  }
  return n;
}

export class ScoreBoard {
  private readonly pool: pg.Pool;
  private readonly board: string;

  constructor(databaseUrl: string, board: string) {
    this.board = board;
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 4 });
    this.pool.on('error', () => {
      // idle client errors must not crash the host process
    });
  }

  async init(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      // serialize concurrent initializers so CREATE ... IF NOT EXISTS does not race
      await client.query('SELECT pg_advisory_xact_lock($1)', [INIT_LOCK_KEY]);
      await client.query(
        `CREATE TABLE IF NOT EXISTS ${ENTRIES} (
          board TEXT NOT NULL,
          player TEXT NOT NULL,
          score BIGINT NOT NULL CHECK (score >= 0),
          seq BIGINT NOT NULL,
          PRIMARY KEY (board, player)
        )`
      );
      await client.query(
        `CREATE INDEX IF NOT EXISTS score_board_entries_rank_idx ON ${ENTRIES} (board, score DESC, seq ASC)`
      );
      await client.query(`CREATE SEQUENCE IF NOT EXISTS ${SEQ}`);
      await client.query('COMMIT');
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  async submit(player: string, score: number): Promise<boolean> {
    const p = checkPlayer(player);
    const s = checkScore(score);
    // Atomic upsert: the WHERE guard is re-evaluated under the row lock, so concurrent
    // submissions from any instance keep the maximum score.
    const r = await this.pool.query(
      `INSERT INTO ${ENTRIES} (board, player, score, seq)
       VALUES ($1, $2, $3, nextval('${SEQ}'))
       ON CONFLICT (board, player) DO UPDATE
         SET score = EXCLUDED.score, seq = EXCLUDED.seq
         WHERE ${ENTRIES}.score < EXCLUDED.score`,
      [this.board, p, s]
    );
    return (r.rowCount ?? 0) > 0;
  }

  async best(player: string): Promise<number | null> {
    const p = checkPlayer(player);
    const r = await this.pool.query(
      `SELECT score FROM ${ENTRIES} WHERE board = $1 AND player = $2`,
      [this.board, p]
    );
    if (r.rows.length === 0) return null;
    return Number((r.rows[0] as { score: string | number }).score);
  }

  async top(n: number): Promise<RankedPlayer[]> {
    const limit = checkCount(n);
    if (limit === 0) return [];
    // RANK() is computed over all board rows before LIMIT is applied.
    const r = await this.pool.query(
      `SELECT player, score, rnk FROM (
         SELECT player, score, seq,
                RANK() OVER (ORDER BY score DESC) AS rnk
         FROM ${ENTRIES}
         WHERE board = $1
       ) ranked
       ORDER BY score DESC, seq ASC
       LIMIT $2`,
      [this.board, limit]
    );
    return (r.rows as Array<{ player: string; score: string | number; rnk: string | number }>).map(
      (row) => ({
        player: row.player,
        score: Number(row.score),
        rank: Number(row.rnk),
      })
    );
  }

  async rankOf(player: string): Promise<number | null> {
    const p = checkPlayer(player);
    const current = await this.best(p);
    if (current === null) return null;
    const r = await this.pool.query(
      `SELECT COUNT(*) AS higher FROM ${ENTRIES} WHERE board = $1 AND score > $2`,
      [this.board, current]
    );
    return Number((r.rows[0] as { higher: string | number }).higher) + 1;
  }

  async remove(player: string): Promise<boolean> {
    const p = checkPlayer(player);
    const r = await this.pool.query(
      `DELETE FROM ${ENTRIES} WHERE board = $1 AND player = $2`,
      [this.board, p]
    );
    return (r.rowCount ?? 0) > 0;
  }

  async reset(): Promise<void> {
    await this.pool.query(`DELETE FROM ${ENTRIES} WHERE board = $1`, [this.board]);
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
