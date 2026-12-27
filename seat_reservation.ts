import pg from 'pg';

export type Db = pg.Pool;
export type SeatState = 'free' | 'held' | 'sold';

type PoolClient = pg.PoolClient;

interface ClaimRow {
  seat_id: string;
  confirmed: boolean;
  expires_at: Date;
}

interface StatusRow {
  seat_id: string;
  confirmed: boolean;
  expires_at: Date;
}

const schemaReady = new WeakMap<object, Promise<void>>();
let holdCounter = 0;

function nextHoldId(): string {
  holdCounter += 1;
  const rnd = Math.random().toString(36).slice(2);
  return 'hold_' + Date.now().toString(36) + '_' + holdCounter.toString(36) + '_' + rnd;
}

async function createSchema(db: Db): Promise<void> {
  const c = await db.connect();
  try {
    await c.query('BEGIN');
    await c.query('SELECT pg_advisory_xact_lock(727274)');
    await c.query(
      'CREATE TABLE IF NOT EXISTS seat_holds (' +
        'hold_id text PRIMARY KEY, ' +
        'show_id text NOT NULL, ' +
        'holder_id text NOT NULL, ' +
        'expires_at timestamptz NOT NULL, ' +
        'confirmed boolean NOT NULL DEFAULT false)'
    );
    await c.query(
      'CREATE TABLE IF NOT EXISTS seat_claims (' +
        'show_id text NOT NULL, ' +
        'seat_id text NOT NULL, ' +
        'hold_id text NOT NULL REFERENCES seat_holds(hold_id) ON DELETE CASCADE, ' +
        'PRIMARY KEY (show_id, seat_id))'
    );
    await c.query('COMMIT');
  } catch (e) {
    await c.query('ROLLBACK').catch(() => undefined);
    throw e;
  } finally {
    c.release();
  }
}

function ensureSchema(db: Db): Promise<void> {
  let p = schemaReady.get(db);
  if (!p) {
    p = createSchema(db);
    schemaReady.set(db, p);
    p.catch(() => {
      schemaReady.delete(db);
    });
  }
  return p;
}

async function withTx<T>(db: Db, fn: (c: PoolClient) => Promise<T>): Promise<T> {
  const c = await db.connect();
  try {
    await c.query('BEGIN');
    try {
      const result = await fn(c);
      await c.query('COMMIT');
      return result;
    } catch (e) {
      await c.query('ROLLBACK').catch(() => undefined);
      throw e;
    }
  } finally {
    c.release();
  }
}

export async function createHold(
  db: Db,
  showId: string,
  seatIds: string[],
  holderId: string,
  ttlSeconds: number,
  now: Date
): Promise<{ holdId: string; expiresAt: Date }> {
  if (!Array.isArray(seatIds) || seatIds.length === 0) {
    throw new Error('seatIds must not be empty');
  }
  if (typeof ttlSeconds !== 'number' || !Number.isFinite(ttlSeconds) || ttlSeconds <= 0) {
    throw new Error('ttlSeconds must be a positive number');
  }
  const seats = Array.from(new Set(seatIds));
  const nowMs = now.getTime();
  const expiresAt = new Date(nowMs + ttlSeconds * 1000);
  const holdId = nextHoldId();

  await ensureSchema(db);
  await withTx(db, async (c) => {
    await c.query('SELECT pg_advisory_xact_lock(hashtext($1))', [showId]);
    const r = await c.query<ClaimRow>(
      'SELECT c.seat_id AS seat_id, h.confirmed AS confirmed, h.expires_at AS expires_at ' +
        'FROM seat_claims c JOIN seat_holds h ON h.hold_id = c.hold_id ' +
        'WHERE c.show_id = $1 AND c.seat_id = ANY($2::text[])',
      [showId, seats]
    );
    const busy = new Set<string>();
    for (const row of r.rows) {
      const expiresMs = new Date(row.expires_at).getTime();
      if (row.confirmed === true || expiresMs > nowMs) {
        busy.add(String(row.seat_id));
      }
    }
    if (busy.size > 0) {
      const list = seats.filter((s) => busy.has(s));
      throw new Error('seats unavailable: ' + list.join(', '));
    }
    // Remaining claims on these seats belong to expired, unconfirmed holds: they count as free.
    await c.query('DELETE FROM seat_claims WHERE show_id = $1 AND seat_id = ANY($2::text[])', [
      showId,
      seats,
    ]);
    await c.query(
      'INSERT INTO seat_holds (hold_id, show_id, holder_id, expires_at, confirmed) VALUES ($1, $2, $3, $4, false)',
      [holdId, showId, holderId, expiresAt]
    );
    await c.query(
      'INSERT INTO seat_claims (show_id, seat_id, hold_id) SELECT $1, s, $2 FROM unnest($3::text[]) AS s',
      [showId, holdId, seats]
    );
  });
  return { holdId, expiresAt };
}

export async function confirmPayment(db: Db, holdId: string, now: Date): Promise<void> {
  const nowMs = now.getTime();
  await ensureSchema(db);
  await withTx(db, async (c) => {
    const found = await c.query<{ show_id: string }>(
      'SELECT show_id FROM seat_holds WHERE hold_id = $1',
      [holdId]
    );
    if (found.rows.length === 0) {
      throw new Error('unknown holdId: ' + holdId);
    }
    const showId = String(found.rows[0].show_id);
    await c.query('SELECT pg_advisory_xact_lock(hashtext($1))', [showId]);
    const r = await c.query<{ confirmed: boolean; expires_at: Date }>(
      'SELECT confirmed, expires_at FROM seat_holds WHERE hold_id = $1 FOR UPDATE',
      [holdId]
    );
    if (r.rows.length === 0) {
      throw new Error('unknown holdId: ' + holdId);
    }
    const row = r.rows[0];
    if (row.confirmed === true) {
      // Repeat confirmation: the existing sale is returned without change.
      return;
    }
    const expiresMs = new Date(row.expires_at).getTime();
    if (expiresMs <= nowMs) {
      throw new Error('hold expired: ' + holdId);
    }
    await c.query('UPDATE seat_holds SET confirmed = true WHERE hold_id = $1', [holdId]);
  });
}

export async function releaseExpired(db: Db, now: Date): Promise<number> {
  await ensureSchema(db);
  return withTx(db, async (c) => {
    const res = await c.query(
      'DELETE FROM seat_holds WHERE confirmed = false AND expires_at <= $1',
      [now]
    );
    return res.rowCount ?? 0;
  });
}

export async function seatStatus(
  db: Db,
  showId: string,
  seatIds: string[],
  now: Date
): Promise<Record<string, SeatState>> {
  const nowMs = now.getTime();
  const result: Record<string, SeatState> = {};
  for (const s of seatIds) {
    result[s] = 'free';
  }
  if (seatIds.length === 0) {
    return result;
  }
  await ensureSchema(db);
  const r = await db.query<StatusRow>(
    'SELECT c.seat_id AS seat_id, h.confirmed AS confirmed, h.expires_at AS expires_at ' +
      'FROM seat_claims c JOIN seat_holds h ON h.hold_id = c.hold_id ' +
      'WHERE c.show_id = $1 AND c.seat_id = ANY($2::text[])',
    [showId, Array.from(new Set(seatIds))]
  );
  for (const row of r.rows) {
    const seat = String(row.seat_id);
    if (row.confirmed === true) {
      result[seat] = 'sold';
    } else if (new Date(row.expires_at).getTime() > nowMs) {
      result[seat] = 'held';
    }
  }
  return result;
}
