import pg from 'pg';

export type CampaignSpec = {
  title: string;
  unitPrice: number;
  discountPercent: number;
  minParticipants: number;
  stock: number;
  deadline: Date;
};

export type JoinResult = 'joined' | 'sold_out' | 'closed';

export type CampaignStatus = 'open' | 'discount_active' | 'refunded';

export interface SettleResult {
  status: CampaignStatus;
  participants: string[];
  pricePerParticipant: number | null;
}

export interface CampaignView {
  id: number;
  participants: string[];
  stock: number;
  minParticipants: number;
  status: string;
  refunded: string[];
}

interface CampaignRow {
  id: number;
  unit_price: number;
  discount_percent: number;
  min_participants: number;
  stock: number;
  deadline: Date;
  status: string;
  title: string;
}

const schemaReady = new WeakMap<pg.Pool, Promise<void>>();

function ensureSchema(pool: pg.Pool): Promise<void> {
  let ready = schemaReady.get(pool);
  if (ready === undefined) {
    const created = (async (): Promise<void> => {
      const client = await pool.connect();
      try {
        await client.query('BEGIN');
        await client.query('SELECT pg_advisory_xact_lock(727274)');
        await client.query(
          `CREATE TABLE IF NOT EXISTS campaigns (
            id SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            unit_price DOUBLE PRECISION NOT NULL,
            discount_percent DOUBLE PRECISION NOT NULL,
            min_participants INTEGER NOT NULL,
            stock INTEGER NOT NULL,
            deadline TIMESTAMPTZ NOT NULL,
            status TEXT NOT NULL DEFAULT 'open'
          )`
        );
        await client.query(
          `CREATE TABLE IF NOT EXISTS campaign_participants (
            campaign_id INTEGER NOT NULL REFERENCES campaigns(id),
            user_id TEXT NOT NULL,
            refunded BOOLEAN NOT NULL DEFAULT FALSE,
            seq BIGSERIAL,
            PRIMARY KEY (campaign_id, user_id)
          )`
        );
        await client.query('COMMIT');
      } catch (err) {
        await client.query('ROLLBACK').catch(() => undefined);
        throw err;
      } finally {
        client.release();
      }
    })();
    schemaReady.set(pool, created);
    created.catch(() => {
      schemaReady.delete(pool);
    });
    ready = created;
  }
  return ready;
}

async function withTx<T>(
  pool: pg.Pool,
  fn: (client: pg.PoolClient) => Promise<T>
): Promise<T> {
  await ensureSchema(pool);
  const client = await pool.connect();
  try {
    await client.query('BEGIN');
    const result = await fn(client);
    await client.query('COMMIT');
    return result;
  } catch (err) {
    await client.query('ROLLBACK').catch(() => undefined);
    throw err;
  } finally {
    client.release();
  }
}

async function lockCampaign(client: pg.PoolClient, campaignId: number): Promise<CampaignRow> {
  const res = await client.query<CampaignRow>(
    'SELECT id, title, unit_price, discount_percent, min_participants, stock, deadline, status FROM campaigns WHERE id = $1 FOR UPDATE',
    [campaignId]
  );
  const row = res.rows[0];
  if (row === undefined) {
    throw new RangeError(`unknown campaign ${campaignId}`);
  }
  return row;
}

async function listParticipants(client: pg.PoolClient, campaignId: number): Promise<string[]> {
  const res = await client.query<{ user_id: string }>(
    'SELECT user_id FROM campaign_participants WHERE campaign_id = $1 ORDER BY seq',
    [campaignId]
  );
  return res.rows.map((r) => r.user_id);
}

function isExpired(row: CampaignRow, now: Date): boolean {
  return now.getTime() >= row.deadline.getTime();
}

function discountedPrice(row: CampaignRow): number {
  return row.unit_price * (1 - row.discount_percent / 100);
}

export async function createCampaign(pool: pg.Pool, spec: CampaignSpec): Promise<number> {
  if (!Number.isFinite(spec.unitPrice) || spec.unitPrice < 0) {
    throw new RangeError('unitPrice must be a non-negative number');
  }
  if (!Number.isFinite(spec.discountPercent) || spec.discountPercent < 0 || spec.discountPercent > 100) {
    throw new RangeError('discountPercent must be between 0 and 100');
  }
  if (!Number.isInteger(spec.minParticipants) || spec.minParticipants < 0) {
    throw new RangeError('minParticipants must be a non-negative integer');
  }
  if (!Number.isInteger(spec.stock) || spec.stock < 0) {
    throw new RangeError('stock must be a non-negative integer');
  }
  if (!(spec.deadline instanceof Date) || Number.isNaN(spec.deadline.getTime())) {
    throw new RangeError('deadline must be a valid Date');
  }
  await ensureSchema(pool);
  const res = await pool.query<{ id: number }>(
    `INSERT INTO campaigns (title, unit_price, discount_percent, min_participants, stock, deadline, status)
     VALUES ($1, $2, $3, $4, $5, $6, 'open') RETURNING id`,
    [spec.title, spec.unitPrice, spec.discountPercent, spec.minParticipants, spec.stock, spec.deadline]
  );
  return Number(res.rows[0].id);
}

export async function join(
  pool: pg.Pool,
  campaignId: number,
  userId: string,
  now: Date
): Promise<JoinResult> {
  return withTx(pool, async (client) => {
    const row = await lockCampaign(client, campaignId);
    if (isExpired(row, now) || row.status !== 'open') {
      return 'closed';
    }
    const existing = await client.query(
      'SELECT 1 FROM campaign_participants WHERE campaign_id = $1 AND user_id = $2',
      [campaignId, userId]
    );
    if ((existing.rowCount ?? 0) > 0) {
      return 'joined';
    }
    const countRes = await client.query<{ n: number }>(
      'SELECT count(*)::int AS n FROM campaign_participants WHERE campaign_id = $1',
      [campaignId]
    );
    const count = Number(countRes.rows[0].n);
    if (count >= row.stock) {
      return 'sold_out';
    }
    await client.query(
      'INSERT INTO campaign_participants (campaign_id, user_id) VALUES ($1, $2)',
      [campaignId, userId]
    );
    return 'joined';
  });
}

export async function withdraw(
  pool: pg.Pool,
  campaignId: number,
  userId: string,
  now: Date
): Promise<boolean> {
  return withTx(pool, async (client) => {
    const row = await lockCampaign(client, campaignId);
    if (isExpired(row, now) || row.status !== 'open') {
      return false;
    }
    const res = await client.query(
      'DELETE FROM campaign_participants WHERE campaign_id = $1 AND user_id = $2',
      [campaignId, userId]
    );
    return (res.rowCount ?? 0) > 0;
  });
}

export async function settle(
  pool: pg.Pool,
  campaignId: number,
  now: Date
): Promise<SettleResult> {
  return withTx(pool, async (client) => {
    const row = await lockCampaign(client, campaignId);
    const participants = await listParticipants(client, campaignId);

    if (row.status === 'discount_active') {
      return {
        status: 'discount_active',
        participants,
        pricePerParticipant: discountedPrice(row),
      };
    }
    if (row.status === 'refunded') {
      return { status: 'refunded', participants, pricePerParticipant: null };
    }

    if (!isExpired(row, now)) {
      return { status: 'open', participants, pricePerParticipant: null };
    }

    if (participants.length >= row.min_participants) {
      await client.query("UPDATE campaigns SET status = 'discount_active' WHERE id = $1", [campaignId]);
      return {
        status: 'discount_active',
        participants,
        pricePerParticipant: discountedPrice(row),
      };
    }

    await client.query("UPDATE campaigns SET status = 'refunded' WHERE id = $1", [campaignId]);
    await client.query(
      'UPDATE campaign_participants SET refunded = TRUE WHERE campaign_id = $1',
      [campaignId]
    );
    return { status: 'refunded', participants, pricePerParticipant: null };
  });
}

export async function getCampaign(pool: pg.Pool, campaignId: number): Promise<CampaignView> {
  await ensureSchema(pool);
  const res = await pool.query<CampaignRow>(
    'SELECT id, title, unit_price, discount_percent, min_participants, stock, deadline, status FROM campaigns WHERE id = $1',
    [campaignId]
  );
  const row = res.rows[0];
  if (row === undefined) {
    throw new RangeError(`unknown campaign ${campaignId}`);
  }
  const partRes = await pool.query<{ user_id: string; refunded: boolean }>(
    'SELECT user_id, refunded FROM campaign_participants WHERE campaign_id = $1 ORDER BY seq',
    [campaignId]
  );
  return {
    id: Number(row.id),
    participants: partRes.rows.map((r) => r.user_id),
    stock: Number(row.stock),
    minParticipants: Number(row.min_participants),
    status: row.status,
    refunded: partRes.rows.filter((r) => r.refunded).map((r) => r.user_id),
  };
}
