import { describe, it, expect, afterEach } from 'vitest';
import { DATABASE_URL } from './sandbox_services';
import { CategoryTree, UnknownCategory, DuplicateName, CycleError } from './category_tree';

const opened: CategoryTree[] = [];
let seq = 0;

async function tree(shop?: string): Promise<CategoryTree> {
  const t = new CategoryTree(DATABASE_URL, shop ?? `shop${++seq}`);
  opened.push(t);
  await t.init();
  return t;
}

async function errorOf(p: Promise<unknown>): Promise<unknown> {
  try {
    await p;
  } catch (e) {
    return e;
  }
  return undefined;
}

afterEach(async () => {
  for (const t of opened.splice(0)) await t.close();
});

describe('category tree', () => {
  it('init can be called twice without error', async () => {
    const t = await tree();
    await expect(t.init()).resolves.toBeUndefined();
    const id = await t.add('a', null);
    expect(typeof id).toBe('number');
  });

  it('add returns a numeric id and children lists it', async () => {
    const t = await tree();
    const id = await t.add('a', null);
    expect(typeof id).toBe('number');
    expect(await t.children(null)).toEqual([{ id, name: 'a' }]);
  });

  it('close resolves and the tree is closed', async () => {
    const t = new CategoryTree(DATABASE_URL, `shop${++seq}`);
    await t.init();
    await t.add('a', null);
    await expect(t.close()).resolves.toBeUndefined();
  });

  it('add with an empty name raises RangeError', async () => {
    const t = await tree();
    expect(await errorOf(t.add('', null))).toBeInstanceOf(RangeError);
  });

  it('a name of only spaces is accepted', async () => {
    const t = await tree();
    const id = await t.add(' ', null);
    expect(typeof id).toBe('number');
  });

  it('same name under the same top-level parent raises DuplicateName', async () => {
    const t = await tree();
    await t.add('a', null);
    expect(await errorOf(t.add('a', null))).toBeInstanceOf(DuplicateName);
  });

  it('same name under different parents is allowed', async () => {
    const t = await tree();
    const p1 = await t.add('p1', null);
    const p2 = await t.add('p2', null);
    await t.add('x', p1);
    const id = await t.add('x', p2);
    expect(typeof id).toBe('number');
  });

  it('name comparison is case-sensitive: Shoes and shoes are different', async () => {
    const t = await tree();
    await t.add('Shoes', null);
    const id = await t.add('shoes', null);
    expect(typeof id).toBe('number');
  });

  it('add with an unknown parent raises UnknownCategory', async () => {
    const t = await tree();
    expect(await errorOf(t.add('x', 987654))).toBeInstanceOf(UnknownCategory);
  });

  it('path lists names from the top-level ancestor down to the category', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const c = await t.add('C', r);
    const g = await t.add('G', c);
    expect(await t.path(g)).toEqual(['R', 'C', 'G']);
    expect(await t.path(r)).toEqual(['R']);
  });

  it('path of an unknown id raises UnknownCategory', async () => {
    const t = await tree();
    expect(await errorOf(t.path(987654))).toBeInstanceOf(UnknownCategory);
  });

  it('children sorts names by JavaScript < order', async () => {
    const t = await tree();
    const b = await t.add('b', null);
    const B = await t.add('B', null);
    const a = await t.add('a', null);
    expect(await t.children(null)).toEqual([
      { id: B, name: 'B' },
      { id: a, name: 'a' },
      { id: b, name: 'b' },
    ]);
  });

  it('children(null) returns only top-level categories', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    await t.add('child', r);
    expect(await t.children(null)).toEqual([{ id: r, name: 'R' }]);
  });

  it('children of an unknown parent raises UnknownCategory', async () => {
    const t = await tree();
    expect(await errorOf(t.children(987654))).toBeInstanceOf(UnknownCategory);
  });

  it('subtree lists the category with depth 0 then descendants depth-first with siblings sorted by name', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const b = await t.add('b', r);
    const a = await t.add('a', r);
    await t.add('z', a);
    const sub = await t.subtree(r);
    expect(sub.map((x) => [x.name, x.depth])).toEqual([
      ['R', 0],
      ['a', 1],
      ['z', 2],
      ['b', 1],
    ]);
    expect(sub[0].id).toBe(r);
    expect(sub[3].id).toBe(b);
  });

  it('subtree of an unknown id raises UnknownCategory', async () => {
    const t = await tree();
    expect(await errorOf(t.subtree(987654))).toBeInstanceOf(UnknownCategory);
  });

  it('move carries the descendants along', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const c = await t.add('C', r);
    const g = await t.add('G', c);
    await t.move(c, null);
    expect(await t.path(g)).toEqual(['C', 'G']);
    expect((await t.children(null)).map((x) => x.name)).toEqual(['C', 'R']);
  });

  it('moving a category under itself raises CycleError and leaves the tree unchanged', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const c = await t.add('C', r);
    expect(await errorOf(t.move(c, c))).toBeInstanceOf(CycleError);
    expect(await t.path(c)).toEqual(['R', 'C']);
  });

  it('moving a category under its descendant raises CycleError and leaves the tree unchanged', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const c = await t.add('C', r);
    const g = await t.add('G', c);
    expect(await errorOf(t.move(r, g))).toBeInstanceOf(CycleError);
    expect(await t.path(g)).toEqual(['R', 'C', 'G']);
  });

  it('moving to the current parent raises DuplicateName', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const c = await t.add('C', r);
    expect(await errorOf(t.move(c, r))).toBeInstanceOf(DuplicateName);
  });

  it('moving into a parent that already has the name raises DuplicateName and leaves the tree unchanged', async () => {
    const t = await tree();
    const p = await t.add('P', null);
    const x1 = await t.add('x', null);
    await t.add('x', p);
    expect(await errorOf(t.move(x1, p))).toBeInstanceOf(DuplicateName);
    expect(await t.path(x1)).toEqual(['x']);
  });

  it('move with an unknown id or unknown target raises UnknownCategory', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    expect(await errorOf(t.move(987654, r))).toBeInstanceOf(UnknownCategory);
    expect(await errorOf(t.move(r, 987654))).toBeInstanceOf(UnknownCategory);
  });

  it('remove cascade deletes the category and its descendants and returns their count', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const c = await t.add('C', r);
    const g = await t.add('G', c);
    const c2 = await t.add('C2', r);
    expect(await t.remove(c, 'cascade')).toBe(2);
    expect(await t.children(r)).toEqual([{ id: c2, name: 'C2' }]);
    expect(await errorOf(t.path(g))).toBeInstanceOf(UnknownCategory);
  });

  it('remove lift deletes only the category and attaches its children to its parent and returns 1', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const c = await t.add('C', r);
    const g = await t.add('G', c);
    expect(await t.remove(c, 'lift')).toBe(1);
    expect(await t.path(g)).toEqual(['R', 'G']);
  });

  it('remove lift with a name clash raises DuplicateName and changes nothing', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const c = await t.add('c', r);
    await t.add('g', r);
    const gUnder = await t.add('g', c);
    expect(await errorOf(t.remove(c, 'lift'))).toBeInstanceOf(DuplicateName);
    expect((await t.children(r)).map((x) => x.name)).toEqual(['c', 'g']);
    expect(await t.path(gUnder)).toEqual(['R', 'c', 'g']);
  });

  it('remove lift does not count the removed category own name as a clash: a child with that name moves under the parent and the call returns 1', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const x = await t.add('X', r);
    await t.add('X', x);
    expect(await t.remove(x, 'lift')).toBe(1);
    expect((await t.children(r)).map((c) => c.name)).toEqual(['X']);
  });

  it('remove of an unknown id raises UnknownCategory for both modes', async () => {
    const t = await tree();
    expect(await errorOf(t.remove(987654, 'cascade'))).toBeInstanceOf(UnknownCategory);
    expect(await errorOf(t.remove(987654, 'lift'))).toBeInstanceOf(UnknownCategory);
  });

  it('two shops in one database keep separate trees', async () => {
    const shopA = `shopA${++seq}`;
    const shopB = `shopB${++seq}`;
    const a = await tree(shopA);
    const b = await tree(shopB);
    const idA = await a.add('shoes', null);
    const idB = await b.add('shoes', null);
    expect(await a.children(null)).toEqual([{ id: idA, name: 'shoes' }]);
    expect(await b.children(null)).toEqual([{ id: idB, name: 'shoes' }]);
  });

  it('an id from another shop is unknown here', async () => {
    const shopA = `shopA${++seq}`;
    const shopB = `shopB${++seq}`;
    const a = await tree(shopA);
    const b = await tree(shopB);
    const idA = await a.add('X', null);
    expect(await errorOf(b.path(idA))).toBeInstanceOf(UnknownCategory);
  });

  it('two concurrent moves that would create a cycle: exactly one succeeds and the other raises CycleError', async () => {
    const shop = `shopC${++seq}`;
    const t1 = await tree(shop);
    const t2 = await tree(shop);
    const a = await t1.add('A', null);
    const b = await t1.add('B', null);
    const results = await Promise.allSettled([t1.move(a, b), t2.move(b, a)]);
    const ok = results.filter((r) => r.status === 'fulfilled');
    const failed = results.filter((r): r is PromiseRejectedResult => r.status === 'rejected');
    expect(ok.length).toBe(1);
    expect(failed.length).toBe(1);
    expect(failed[0].reason).toBeInstanceOf(CycleError);
  });

  it('two concurrent adds of the same name under one parent: exactly one succeeds and the other raises DuplicateName', async () => {
    const shop = `shopD${++seq}`;
    const t1 = await tree(shop);
    const t2 = await tree(shop);
    const results = await Promise.allSettled([t1.add('same', null), t2.add('same', null)]);
    const ok = results.filter((r) => r.status === 'fulfilled');
    const failed = results.filter((r): r is PromiseRejectedResult => r.status === 'rejected');
    expect(ok.length).toBe(1);
    expect(failed.length).toBe(1);
    expect(failed[0].reason).toBeInstanceOf(DuplicateName);
  });

  it('the three error classes are distinguishable', async () => {
    const t = await tree();
    const r = await t.add('R', null);
    const c = await t.add('C', r);
    await t.add('D', r);
    const dup = await errorOf(t.add('C', r));
    expect(dup).toBeInstanceOf(DuplicateName);
    expect(dup).not.toBeInstanceOf(CycleError);
    expect(dup).not.toBeInstanceOf(UnknownCategory);
    const cyc = await errorOf(t.move(r, c));
    expect(cyc).toBeInstanceOf(CycleError);
    expect(cyc).not.toBeInstanceOf(DuplicateName);
    const unk = await errorOf(t.path(987654));
    expect(unk).toBeInstanceOf(UnknownCategory);
    expect(unk).not.toBeInstanceOf(CycleError);
  });
});
