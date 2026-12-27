import type { Pool, PoolClient } from 'pg';

export type RequestResult = { callId: string; driverId: string | null; status: 'offered' | 'unmatched' };
export type RespondResult = { status: 'accepted' | 'offered' | 'unmatched'; driverId: string | null };

export interface CallMatcher {
  addDriver(driverId: string, lat: number, lng: number): Promise<void>;
  markFree(driverId: string): Promise<void>;
  requestCall(passengerLat: number, passengerLng: number): Promise<RequestResult>;
  respond(callId: string, driverId: string, accept: boolean): Promise<RespondResult>;
}

type DriverRow = { driver_id: string; lat: number; lng: number };

type CallRow = {
  call_id: string;
  p_lat: number;
  p_lng: number;
  status: string;
  driver_id: string | null;
  rejected: string[];
  expires_ms: number | null;
};

const DRIVERS = 'taxi_call_drivers';
const CALLS = 'taxi_call_calls';
const EARTH_RADIUS_M = 6371000;

let idCounter = 0;

function checkCoord(lat: unknown, lng: unknown, label: string): void {
  if (typeof lat !== 'number' || !Number.isFinite(lat) || lat < -90 || lat > 90) {
    throw new TypeError(label + ' enlemi -90 ile 90 arasinda sonlu bir sayi olmali');
  }
  if (typeof lng !== 'number' || !Number.isFinite(lng) || lng < -180 || lng > 180) {
    throw new TypeError(label + ' boylamı -180 ile 180 arasinda sonlu bir sayi olmali');
  }
}

function toRad(deg: number): number {
  return (deg * Math.PI) / 180;
}

function haversine(lat1: number, lng1: number, lat2: number, lng2: number): number {
  const dLat = toRad(lat2 - lat1);
  const dLng = toRad(lng2 - lng1);
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) * Math.sin(dLng / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(Math.max(0, 1 - a)));
  return EARTH_RADIUS_M * c;
}

async function withTx<T>(pool: Pool, fn: (c: PoolClient) => Promise<T>): Promise<T> {
  const c = await pool.connect();
  try {
    await c.query('BEGIN');
    const result = await fn(c);
    await c.query('COMMIT');
    return result;
  } catch (err) {
    try {
      await c.query('ROLLBACK');
    } catch (_ignored) {
      // ignore rollback failure; original error is rethrown
    }
    throw err;
  } finally {
    c.release();
  }
}

// Tries the nearest free driver (not rejected for this call) and claims it atomically.
// Must run inside a transaction; updates the call row accordingly.
async function passOn(
  c: PoolClient,
  callId: string,
  pLat: number,
  pLng: number,
  rejected: string[],
  timeoutMs: number,
): Promise<{ status: 'offered' | 'unmatched'; driverId: string | null }> {
  const cands = await c.query<DriverRow>(
    `SELECT driver_id, lat, lng FROM ${DRIVERS} WHERE status = 'free' AND NOT (driver_id = ANY($1::text[]))`,
    [rejected],
  );
  const ranked = cands.rows
    .map((r) => ({ id: r.driver_id, d: haversine(pLat, pLng, r.lat, r.lng) }))
    .sort((a, b) => a.d - b.d);

  for (const cand of ranked) {
    const claim = await c.query(
      `UPDATE ${DRIVERS} SET status = 'offered' WHERE driver_id = $1 AND status = 'free'`,
      [cand.id],
    );
    if ((claim.rowCount ?? 0) > 0) {
      await c.query(
        `UPDATE ${CALLS} SET status = 'offered', driver_id = $2, expires_ms = $3, rejected = $4::text[] WHERE call_id = $1`,
        [callId, cand.id, Date.now() + timeoutMs, rejected],
      );
      return { status: 'offered', driverId: cand.id };
    }
  }

  await c.query(
    `UPDATE ${CALLS} SET status = 'unmatched', driver_id = NULL, expires_ms = NULL, rejected = $2::text[] WHERE call_id = $1`,
    [callId, rejected],
  );
  return { status: 'unmatched', driverId: null };
}

export async function createCallMatcher(pool: Pool, acceptTimeoutMs: number): Promise<CallMatcher> {
  if (typeof acceptTimeoutMs !== 'number' || Number.isNaN(acceptTimeoutMs) || acceptTimeoutMs <= 0) {
    throw new TypeError('acceptTimeoutMs pozitif bir sayi olmali');
  }

  const setup = await pool.connect();
  try {
    await setup.query('BEGIN');
    await setup.query('SELECT pg_advisory_xact_lock(727274)');
    await setup.query(
      `CREATE TABLE IF NOT EXISTS ${DRIVERS} (
        driver_id text PRIMARY KEY,
        lat double precision NOT NULL,
        lng double precision NOT NULL,
        status text NOT NULL CHECK (status IN ('free', 'busy', 'offered'))
      )`,
    );
    await setup.query(
      `CREATE TABLE IF NOT EXISTS ${CALLS} (
        call_id text PRIMARY KEY,
        p_lat double precision NOT NULL,
        p_lng double precision NOT NULL,
        status text NOT NULL,
        driver_id text NULL,
        rejected text[] NOT NULL DEFAULT '{}',
        expires_ms double precision NULL
      )`,
    );
    await setup.query('COMMIT');
  } catch (err) {
    try {
      await setup.query('ROLLBACK');
    } catch (_ignored) {
      // ignore
    }
    throw err;
  } finally {
    setup.release();
  }

  const timeoutMs = acceptTimeoutMs;

  const matcher: CallMatcher = {
    async addDriver(driverId: string, lat: number, lng: number): Promise<void> {
      if (typeof driverId !== 'string' || driverId.length === 0) {
        throw new TypeError('driverId bos olmayan bir metin olmali');
      }
      checkCoord(lat, lng, 'sürücü');
      await pool.query(
        `INSERT INTO ${DRIVERS} (driver_id, lat, lng, status) VALUES ($1, $2, $3, 'free')
         ON CONFLICT (driver_id) DO UPDATE SET lat = EXCLUDED.lat, lng = EXCLUDED.lng`,
        [driverId, lat, lng],
      );
    },

    async markFree(driverId: string): Promise<void> {
      await pool.query(
        `UPDATE ${DRIVERS} SET status = 'free' WHERE driver_id = $1 AND status = 'busy'`,
        [driverId],
      );
    },

    async requestCall(passengerLat: number, passengerLng: number): Promise<RequestResult> {
      checkCoord(passengerLat, passengerLng, 'yolcu');
      idCounter += 1;
      const callId =
        'call_' +
        Date.now().toString(36) +
        '_' +
        idCounter.toString(36) +
        '_' +
        Math.random().toString(36).slice(2, 10);

      const res = await withTx(pool, async (c) => {
        await c.query(
          `INSERT INTO ${CALLS} (call_id, p_lat, p_lng, status, driver_id, rejected, expires_ms)
           VALUES ($1, $2, $3, 'unmatched', NULL, '{}', NULL)`,
          [callId, passengerLat, passengerLng],
        );
        return passOn(c, callId, passengerLat, passengerLng, [], timeoutMs);
      });
      return { callId, driverId: res.driverId, status: res.status };
    },

    async respond(callId: string, driverId: string, accept: boolean): Promise<RespondResult> {
      return withTx(pool, async (c): Promise<RespondResult> => {
        const r = await c.query<CallRow>(
          `SELECT call_id, p_lat, p_lng, status, driver_id, rejected, expires_ms
           FROM ${CALLS} WHERE call_id = $1 FOR UPDATE`,
          [callId],
        );
        const row = r.rows[0];
        if (!row) {
          throw new RangeError('bilinmeyen callId');
        }
        if (row.status !== 'offered' || row.driver_id !== driverId) {
          throw new RangeError('bu sürücüye bu çağrı için teklif yapilmadi');
        }

        const expired = row.expires_ms !== null && Date.now() > row.expires_ms;
        if (!expired && accept) {
          await c.query(`UPDATE ${DRIVERS} SET status = 'busy' WHERE driver_id = $1`, [driverId]);
          await c.query(
            `UPDATE ${CALLS} SET status = 'accepted', expires_ms = NULL WHERE call_id = $1`,
            [callId],
          );
          return { status: 'accepted', driverId };
        }

        // Rejected, or the acceptance window has passed: free the driver and pass the call on.
        await c.query(`UPDATE ${DRIVERS} SET status = 'free' WHERE driver_id = $1 AND status = 'offered'`, [
          driverId,
        ]);
        const rejected = row.rejected.filter((d) => d !== driverId).concat([driverId]);
        const next = await passOn(c, callId, row.p_lat, row.p_lng, rejected, timeoutMs);
        return { status: next.status, driverId: next.driverId };
      });
    },
  };

  return matcher;
}
