import pg from 'pg';

interface DriverRow { id: string; lat: number; lon: number; busy: string | null; }
interface CallRow { id: string; lat: number; lon: number; timeoutMs: number; offered: string | null; offeredAt: number | null; accepted: string | null; }

const Q: string = String.fromCharCode(34);

function haversineKm(lat1: number, lon1: number, lat2: number, lon2: number): number {
  const rad = (d: number): number => (d * Math.PI) / 180;
  const dLat = rad(lat2 - lat1);
  const dLon = rad(lon2 - lon1);
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(rad(lat1)) * Math.cos(rad(lat2)) * Math.sin(dLon / 2) ** 2;
  return 2 * 6371 * Math.asin(Math.min(1, Math.sqrt(a)));
}

function skipKey(callId: string, driverId: string): string {
  return callId.length + ':' + callId + '|' + driverId;
}

function nullableText(v: unknown): string | null {
  return v === null || v === undefined ? null : String(v);
}

function nullableNumber(v: unknown): number | null {
  return v === null || v === undefined ? null : Number(v);
}

function checkNumber(v: number, name: string): void {
  if (typeof v !== 'number' || !Number.isFinite(v)) {
    throw new TypeError(name + ' must be a finite number');
  }
}

export class DispatchService {
  private readonly pool: pg.Pool;
  private readonly lockKey: string;
  private readonly sq: string;
  private readonly ready: Promise<void>;

  constructor(databaseUrl: string, schema: string) {
    this.lockKey = 'dispatch:' + schema;
    this.sq = Q + schema.split(Q).join(Q + Q) + Q;
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 5 });
    this.ready = this.tx(async (c) => {
      await c.query('CREATE SCHEMA IF NOT EXISTS ' + this.sq);
      await c.query(
        'CREATE TABLE IF NOT EXISTS ' + this.sq + '.drivers (' +
        'driver_id text PRIMARY KEY, lat double precision NOT NULL, lon double precision NOT NULL, busy_call text)'
      );
      await c.query(
        'CREATE TABLE IF NOT EXISTS ' + this.sq + '.calls (' +
        'call_id text PRIMARY KEY, lat double precision NOT NULL, lon double precision NOT NULL, ' +
        'timeout_ms double precision NOT NULL, offered_driver text, offered_at double precision, accepted_driver text)'
      );
      await c.query(
        'CREATE TABLE IF NOT EXISTS ' + this.sq + '.call_skips (' +
        'call_id text NOT NULL, driver_id text NOT NULL, PRIMARY KEY (call_id, driver_id))'
      );
    });
    this.ready.catch(() => undefined);
  }

  private async tx<T>(fn: (c: pg.PoolClient) => Promise<T>): Promise<T> {
    const c = await this.pool.connect();
    try {
      await c.query('BEGIN');
      await c.query('SELECT pg_advisory_xact_lock(hashtext($1))', [this.lockKey]);
      const result = await fn(c);
      await c.query('COMMIT');
      return result;
    } catch (err) {
      await c.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      c.release();
    }
  }

  private async loadDrivers(c: pg.PoolClient): Promise<DriverRow[]> {
    const r = await c.query('SELECT driver_id, lat, lon, busy_call FROM ' + this.sq + '.drivers');
    return r.rows.map((row) => ({
      id: String(row.driver_id),
      lat: Number(row.lat),
      lon: Number(row.lon),
      busy: nullableText(row.busy_call),
    }));
  }

  private async loadCalls(c: pg.PoolClient): Promise<CallRow[]> {
    const r = await c.query(
      'SELECT call_id, lat, lon, timeout_ms, offered_driver, offered_at, accepted_driver FROM ' + this.sq + '.calls'
    );
    return r.rows.map((row) => ({
      id: String(row.call_id),
      lat: Number(row.lat),
      lon: Number(row.lon),
      timeoutMs: Number(row.timeout_ms),
      offered: nullableText(row.offered_driver),
      offeredAt: nullableNumber(row.offered_at),
      accepted: nullableText(row.accepted_driver),
    }));
  }

  private async loadSkips(c: pg.PoolClient): Promise<Set<string>> {
    const r = await c.query('SELECT call_id, driver_id FROM ' + this.sq + '.call_skips');
    const out = new Set<string>();
    for (const row of r.rows) {
      out.add(skipKey(String(row.call_id), String(row.driver_id)));
    }
    return out;
  }

  // Processes every offer whose time limit has passed at nowMs: the driver is
  // skipped for that call and the call moves to the nearest free driver.
  private async sweep(c: pg.PoolClient, nowMs: number): Promise<void> {
    for (;;) {
      const calls = await this.loadCalls(c);
      const hit = calls.find(
        (call) =>
          call.offered !== null &&
          call.offeredAt !== null &&
          nowMs - call.offeredAt >= call.timeoutMs
      );
      if (!hit || hit.offered === null) {
        return;
      }
      await this.passOn(c, hit, hit.offered, nowMs);
    }
  }

  private async passOn(c: pg.PoolClient, call: CallRow, skipDriver: string, nowMs: number): Promise<string | null> {
    await c.query(
      'INSERT INTO ' + this.sq + '.call_skips (call_id, driver_id) VALUES ($1, $2) ON CONFLICT DO NOTHING',
      [call.id, skipDriver]
    );
    await c.query(
      'UPDATE ' + this.sq + '.calls SET offered_driver = NULL, offered_at = NULL WHERE call_id = $1',
      [call.id]
    );
    return this.offerNext(c, call, nowMs);
  }

  // Offers the call to the nearest driver that is free, not holding another open
  // offer, and not already skipped for this call. Returns null when none exists.
  private async offerNext(c: pg.PoolClient, call: CallRow, nowMs: number): Promise<string | null> {
    const drivers = await this.loadDrivers(c);
    const calls = await this.loadCalls(c);
    const skips = await this.loadSkips(c);
    const held = new Set<string>();
    for (const k of calls) {
      if (k.offered !== null && k.accepted === null) {
        held.add(k.offered);
      }
    }
    const candidates = drivers
      .filter((d) => d.busy === null && !held.has(d.id) && !skips.has(skipKey(call.id, d.id)))
      .map((d) => ({ id: d.id, dist: haversineKm(call.lat, call.lon, d.lat, d.lon) }));
    if (candidates.length === 0) {
      return null;
    }
    candidates.sort((x, y) => {
      if (x.dist !== y.dist) return x.dist - y.dist;
      return x.id < y.id ? -1 : x.id > y.id ? 1 : 0;
    });
    const best = candidates[0];
    if (!best) {
      return null;
    }
    await c.query(
      'UPDATE ' + this.sq + '.calls SET offered_driver = $2, offered_at = $3 WHERE call_id = $1',
      [call.id, best.id, nowMs]
    );
    return best.id;
  }

  async addDriver(driverId: string, lat: number, lon: number): Promise<void> {
    checkNumber(lat, 'lat');
    checkNumber(lon, 'lon');
    await this.ready;
    await this.tx(async (c) => {
      await c.query(
        'INSERT INTO ' + this.sq + '.drivers (driver_id, lat, lon) VALUES ($1, $2, $3) ' +
        'ON CONFLICT (driver_id) DO UPDATE SET lat = EXCLUDED.lat, lon = EXCLUDED.lon',
        [driverId, lat, lon]
      );
    });
  }

  async setDriverFree(driverId: string): Promise<void> {
    await this.ready;
    await this.tx(async (c) => {
      await c.query('UPDATE ' + this.sq + '.drivers SET busy_call = NULL WHERE driver_id = $1', [driverId]);
    });
  }

  requestCall(callId: string, lat: number, lon: number, acceptTimeoutMs: number, nowMs: number): Promise<string | null> {
    checkNumber(lat, 'lat');
    checkNumber(lon, 'lon');
    checkNumber(acceptTimeoutMs, 'acceptTimeoutMs');
    checkNumber(nowMs, 'nowMs');
    return this.ready.then(() =>
      this.tx<string | null>(async (c) => {
        await this.sweep(c, nowMs);
        const calls = await this.loadCalls(c);
        const existing = calls.find((k) => k.id === callId);
        if (existing) {
          return existing.offered;
        }
        await c.query(
          'INSERT INTO ' + this.sq + '.calls (call_id, lat, lon, timeout_ms) VALUES ($1, $2, $3, $4)',
          [callId, lat, lon, acceptTimeoutMs]
        );
        const call: CallRow = {
          id: callId,
          lat: lat,
          lon: lon,
          timeoutMs: acceptTimeoutMs,
          offered: null,
          offeredAt: null,
          accepted: null,
        };
        return this.offerNext(c, call, nowMs);
      })
    );
  }

  declineCall(callId: string, driverId: string, nowMs: number): Promise<string | null> {
    return this.ready.then(() =>
      this.tx<string | null>(async (c) => {
        await this.sweep(c, nowMs);
        const calls = await this.loadCalls(c);
        const call = calls.find((k) => k.id === callId);
        if (!call || call.accepted !== null) {
          return null;
        }
        if (call.offered !== driverId) {
          return call.offered;
        }
        return this.passOn(c, call, driverId, nowMs);
      })
    );
  }

  acceptCall(callId: string, driverId: string, nowMs: number): Promise<boolean> {
    return this.ready.then(() =>
      this.tx<boolean>(async (c) => {
        await this.sweep(c, nowMs);
        const calls = await this.loadCalls(c);
        const call = calls.find((k) => k.id === callId);
        if (!call || call.accepted !== null || call.offered !== driverId) {
          return false;
        }
        await c.query(
          'UPDATE ' + this.sq + '.calls SET accepted_driver = $2, offered_driver = NULL, offered_at = NULL WHERE call_id = $1',
          [callId, driverId]
        );
        await c.query(
          'UPDATE ' + this.sq + '.drivers SET busy_call = $2 WHERE driver_id = $1',
          [driverId, callId]
        );
        return true;
      })
    );
  }

  getOffer(callId: string, nowMs: number): Promise<string | null> {
    return this.ready.then(() =>
      this.tx<string | null>(async (c) => {
        await this.sweep(c, nowMs);
        const calls = await this.loadCalls(c);
        const call = calls.find((k) => k.id === callId);
        return call ? call.offered : null;
      })
    );
  }

  async close(): Promise<void> {
    await this.ready.catch(() => undefined);
    await this.pool.end();
  }
}
