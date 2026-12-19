import pg from 'pg';

export class UnknownCategory extends Error {
  constructor(message?: string) {
    super(message);
    this.name = 'UnknownCategory';
  }
}

export class DuplicateName extends Error {
  constructor(message?: string) {
    super(message);
    this.name = 'DuplicateName';
  }
}

export class CycleError extends Error {
  constructor(message?: string) {
    super(message);
    this.name = 'CycleError';
  }
}

interface Row {
  id: number;
  parent: number | null;
  name: string;
}

interface DbRow {
  id: string | number;
  parent_id: string | number | null;
  name: string;
}

function byName(a: { name: string }, b: { name: string }): number {
  if (a.name < b.name) return -1;
  if (a.name > b.name) return 1;
  return 0;
}

function index(rows: Row[]): Map<number, Row> {
  const m = new Map<number, Row>();
  for (const r of rows) m.set(r.id, r);
  return m;
}

function ensure(byId: Map<number, Row>, id: number): Row {
  const r = byId.get(id);
  if (r === undefined) throw new UnknownCategory('unknown category ' + String(id));
  return r;
}

function isUniqueViolation(e: unknown): boolean {
  return typeof e === 'object' && e !== null && (e as { code?: unknown }).code === '23505';
}

async function loadRows(c: pg.PoolClient, shop: string): Promise<Row[]> {
  const r = await c.query('SELECT id, parent_id, name FROM shop_categories WHERE shop = $1', [shop]);
  return r.rows.map((x: DbRow) => ({
    id: Number(x.id),
    parent: x.parent_id === null ? null : Number(x.parent_id),
    name: x.name,
  }));
}

function descendantIds(rows: Row[], id: number): number[] {
  const out: number[] = [];
  const stack: number[] = [id];
  while (stack.length > 0) {
    const cur = stack.pop() as number;
    out.push(cur);
    for (const r of rows) {
      if (r.parent === cur) stack.push(r.id);
    }
  }
  return out;
}

export class CategoryTree {
  private readonly pool: pg.Pool;
  private readonly lockKey: string;

  constructor(databaseUrl: string, private readonly shop: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 4 });
    this.pool.on('error', () => undefined);
    this.lockKey = 'category_tree:' + shop;
  }

  private async tx<T>(fn: (c: pg.PoolClient) => Promise<T>): Promise<T> {
    const c = await this.pool.connect();
    try {
      await c.query('BEGIN');
      await c.query('SELECT pg_advisory_xact_lock(hashtext($1))', [this.lockKey]);
      const out = await fn(c);
      await c.query('COMMIT');
      return out;
    } catch (e) {
      await c.query('ROLLBACK').catch(() => undefined);
      if (isUniqueViolation(e)) throw new DuplicateName('duplicate name');
      throw e;
    } finally {
      c.release();
    }
  }

  private async read<T>(fn: (c: pg.PoolClient) => Promise<T>): Promise<T> {
    const c = await this.pool.connect();
    try {
      return await fn(c);
    } finally {
      c.release();
    }
  }

  async init(): Promise<void> {
    await this.tx(async (c) => {
      await c.query(
        'CREATE TABLE IF NOT EXISTS shop_categories (' +
          'id BIGSERIAL PRIMARY KEY, ' +
          'shop TEXT NOT NULL, ' +
          'parent_id BIGINT REFERENCES shop_categories(id) ON DELETE CASCADE, ' +
          'name TEXT NOT NULL)',
      );
      await c.query(
        'CREATE UNIQUE INDEX IF NOT EXISTS shop_categories_top_uq ON shop_categories (shop, name) WHERE parent_id IS NULL',
      );
      await c.query(
        'CREATE UNIQUE INDEX IF NOT EXISTS shop_categories_sub_uq ON shop_categories (shop, parent_id, name) WHERE parent_id IS NOT NULL',
      );
    });
  }

  async add(name: string, parentId: number | null): Promise<number> {
    if (name.length === 0) throw new RangeError('category name must not be empty');
    return this.tx(async (c) => {
      const rows = await loadRows(c, this.shop);
      if (parentId !== null) ensure(index(rows), parentId);
      if (rows.some((r) => r.parent === parentId && r.name === name)) {
        throw new DuplicateName('duplicate name: ' + name);
      }
      const res = await c.query(
        'INSERT INTO shop_categories (shop, parent_id, name) VALUES ($1, $2, $3) RETURNING id',
        [this.shop, parentId, name],
      );
      return Number(res.rows[0].id);
    });
  }

  async path(id: number): Promise<string[]> {
    return this.read(async (c) => {
      const byId = index(await loadRows(c, this.shop));
      let cur: Row = ensure(byId, id);
      const names: string[] = [cur.name];
      while (cur.parent !== null) {
        cur = ensure(byId, cur.parent);
        names.unshift(cur.name);
      }
      return names;
    });
  }

  async children(parentId: number | null): Promise<{ id: number; name: string }[]> {
    return this.read(async (c) => {
      const rows = await loadRows(c, this.shop);
      if (parentId !== null) ensure(index(rows), parentId);
      return rows
        .filter((r) => r.parent === parentId)
        .sort(byName)
        .map((r) => ({ id: r.id, name: r.name }));
    });
  }

  async subtree(id: number): Promise<{ id: number; name: string; depth: number }[]> {
    return this.read(async (c) => {
      const rows = await loadRows(c, this.shop);
      const byId = index(rows);
      ensure(byId, id);
      const out: { id: number; name: string; depth: number }[] = [];
      const walk = (nodeId: number, depth: number): void => {
        const node = ensure(byId, nodeId);
        out.push({ id: node.id, name: node.name, depth });
        const kids = rows.filter((r) => r.parent === nodeId).sort(byName);
        for (const k of kids) walk(k.id, depth + 1);
      };
      walk(id, 0);
      return out;
    });
  }

  async move(id: number, newParentId: number | null): Promise<void> {
    await this.tx(async (c) => {
      const rows = await loadRows(c, this.shop);
      const byId = index(rows);
      const node = ensure(byId, id);
      if (newParentId !== null) {
        ensure(byId, newParentId);
        let cur: Row | undefined = byId.get(newParentId);
        while (cur !== undefined) {
          if (cur.id === id) throw new CycleError('cannot move a category under itself');
          cur = cur.parent === null ? undefined : byId.get(cur.parent);
        }
      }
      if (rows.some((r) => r.parent === newParentId && r.name === node.name)) {
        throw new DuplicateName('duplicate name: ' + node.name);
      }
      await c.query('UPDATE shop_categories SET parent_id = $1 WHERE id = $2 AND shop = $3', [
        newParentId,
        id,
        this.shop,
      ]);
    });
  }

  async remove(id: number, mode: 'cascade' | 'lift'): Promise<number> {
    return this.tx(async (c) => {
      const rows = await loadRows(c, this.shop);
      const byId = index(rows);
      const node = ensure(byId, id);
      if (mode === 'cascade') {
        const ids = descendantIds(rows, id);
        await c.query('DELETE FROM shop_categories WHERE shop = $1 AND id = ANY($2::bigint[])', [
          this.shop,
          ids,
        ]);
        return ids.length;
      }
      const kids = rows.filter((r) => r.parent === id);
      const siblingNames = new Set<string>(
        rows.filter((r) => r.parent === node.parent && r.id !== id).map((r) => r.name),
      );
      for (const k of kids) {
        if (siblingNames.has(k.name)) throw new DuplicateName('duplicate name: ' + k.name);
      }
      // Give the removed row a placeholder name first so that children who
      // share its name do not collide with it in the unique indexes.
      await c.query('UPDATE shop_categories SET name = $1 WHERE id = $2 AND shop = $3', [
        '__removing__' + String(id),
        id,
        this.shop,
      ]);
      await c.query(
        'UPDATE shop_categories SET parent_id = $1 WHERE shop = $2 AND parent_id = $3',
        [node.parent, this.shop, id],
      );
      await c.query('DELETE FROM shop_categories WHERE shop = $1 AND id = $2', [this.shop, id]);
      return 1;
    });
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
