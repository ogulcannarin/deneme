// @ts-ignore
import pg from 'pg';

export type OrderStatus = 'created' | 'processed';

export interface NewOrder {
  customerId: string;
  items: string[];
}

export interface Order extends NewOrder {
  id: number;
  status: OrderStatus;
}

export interface OrderStore {
  findById(id: number): Promise<Order | undefined>;
  markProcessed(id: number): Promise<boolean>;
}

const MAX_ID = 2147483647;

function isValidId(id: number): boolean {
  return Number.isInteger(id) && id >= 1 && id <= MAX_ID;
}

export class OrderRepository implements OrderStore {
  private readonly pool: any;
  private readonly ready: Promise<void>;

  constructor(connectionString: string) {
    this.pool = new pg.Pool({ connectionString, max: 4 });
    this.pool.on('error', () => {});
    this.ready = this.ensureSchema();
    this.ready.catch(() => {});
  }

  private async ensureSchema(): Promise<void> {
    const client: any = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock(7405001)');
      await client.query(
        "CREATE TABLE IF NOT EXISTS orders (id SERIAL PRIMARY KEY, customer_id TEXT NOT NULL, items JSONB NOT NULL, status TEXT NOT NULL DEFAULT 'created')"
      );
      await client.query('COMMIT');
    } catch (err) {
      await client.query('ROLLBACK').catch(() => {});
      throw err;
    } finally {
      client.release();
    }
  }

  async close(): Promise<void> {
    await this.ready.catch(() => {});
    await this.pool.end();
  }

  async save(input: NewOrder): Promise<Order> {
    await this.ready;
    const items = [...input.items];
    const res: any = await this.pool.query(
      'INSERT INTO orders (customer_id, items, status) VALUES ($1, $2, $3) RETURNING id',
      [input.customerId, JSON.stringify(items), 'created']
    );
    return {
      id: Number(res.rows[0].id),
      customerId: input.customerId,
      items,
      status: 'created',
    };
  }

  async findById(id: number): Promise<Order | undefined> {
    if (!isValidId(id)) return undefined;
    await this.ready;
    const res: any = await this.pool.query(
      'SELECT id, customer_id, items, status FROM orders WHERE id = $1',
      [id]
    );
    if (res.rows.length === 0) return undefined;
    const row = res.rows[0];
    return {
      id: Number(row.id),
      customerId: row.customer_id as string,
      items: row.items as string[],
      status: row.status as OrderStatus,
    };
  }

  async markProcessed(id: number): Promise<boolean> {
    if (!isValidId(id)) return false;
    await this.ready;
    const res: any = await this.pool.query(
      "UPDATE orders SET status = 'processed' WHERE id = $1",
      [id]
    );
    return res.rowCount > 0;
  }
}
