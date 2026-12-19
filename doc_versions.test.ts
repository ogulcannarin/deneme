import { describe, it, expect } from 'vitest';
import { DocStore, VersionConflict } from './doc_versions';
import { DATABASE_URL } from './sandbox_services';

async function open(): Promise<DocStore> {
  const store = new DocStore(DATABASE_URL);
  await store.init();
  return store;
}

async function withStore(fn: (s: DocStore) => Promise<void>): Promise<void> {
  const s = await open();
  try {
    await fn(s);
  } finally {
    await s.close();
  }
}

async function conflictOf(p: Promise<unknown>): Promise<VersionConflict> {
  try {
    await p;
  } catch (e) {
    if (e instanceof VersionConflict) return e;
    throw e;
  }
  throw new Error('the call resolved, but a VersionConflict was expected');
}

async function rangeErrorOf(p: Promise<unknown>): Promise<RangeError> {
  try {
    await p;
  } catch (e) {
    if (e instanceof RangeError) return e;
    throw e;
  }
  throw new Error('the call resolved, but a RangeError was expected');
}

describe('init', () => {
  it('init creates the tables and can be called twice on the same store', () =>
    withStore(async (s) => {
      await s.init();
      await s.init();
      expect(await s.get('init_unknown')).toBeNull();
    }));

  it('a DocStore created after another store init sees versions saved by the first store', async () => {
    const first = await open();
    const second = new DocStore(DATABASE_URL);
    try {
      expect(await first.save('init_shared', 'a', 0)).toBe(1);
      await second.init();
      expect(await second.get('init_shared')).toEqual({ version: 1, content: 'a' });
    } finally {
      await second.close();
      await first.close();
    }
  });
});

describe('save', () => {
  it('saving a new document with expectedVersion 0 resolves with version 1', () =>
    withStore(async (s) => {
      expect(await s.save('save_new', 'first', 0)).toBe(1);
    }));

  it('saving with expectedVersion equal to the latest version resolves with latest plus one', () =>
    withStore(async (s) => {
      expect(await s.save('save_seq', 'a', 0)).toBe(1);
      expect(await s.save('save_seq', 'b', 1)).toBe(2);
      expect(await s.save('save_seq', 'c', 2)).toBe(3);
    }));

  it('the README example: two saves succeed and a stale save rejects with VersionConflict whose current is 2', () =>
    withStore(async (s) => {
      expect(await s.save('readme', 'v1', 0)).toBe(1);
      expect(await s.save('readme', 'v2', 1)).toBe(2);
      const err = await conflictOf(s.save('readme', 'x', 1));
      expect(err.current).toBe(2);
    }));

  it('saving a new document with expectedVersion 1 rejects with VersionConflict whose current is 0 and stores nothing', () =>
    withStore(async (s) => {
      const err = await conflictOf(s.save('save_wrong_new', 'a', 1));
      expect(err.current).toBe(0);
      expect(await s.get('save_wrong_new')).toBeNull();
    }));

  it('a rejected save stores nothing: history and latest version are unchanged', () =>
    withStore(async (s) => {
      expect(await s.save('save_reject', 'a', 0)).toBe(1);
      const err = await conflictOf(s.save('save_reject', 'b', 0));
      expect(err.current).toBe(1);
      const hist = await s.history('save_reject');
      expect(hist).toEqual([{ version: 1, length: 1 }]);
      expect(await s.get('save_reject')).toEqual({ version: 1, content: 'a' });
    }));

  it('an expectedVersion above the latest version rejects with VersionConflict whose current is the latest version', () =>
    withStore(async (s) => {
      expect(await s.save('save_high', 'a', 0)).toBe(1);
      const err = await conflictOf(s.save('save_high', 'b', 5));
      expect(err.current).toBe(1);
      expect(await s.get('save_high')).toEqual({ version: 1, content: 'a' });
    }));

  it('an expectedVersion below the latest version rejects with VersionConflict whose current is the latest version', () =>
    withStore(async (s) => {
      expect(await s.save('save_low', 'a', 0)).toBe(1);
      expect(await s.save('save_low', 'b', 1)).toBe(2);
      const err = await conflictOf(s.save('save_low', 'c', 0));
      expect(err.current).toBe(2);
    }));

  it('every saved version is kept: earlier versions stay readable after later saves', () =>
    withStore(async (s) => {
      await s.save('keep_all', 'one', 0);
      await s.save('keep_all', 'two', 1);
      await s.save('keep_all', 'three', 2);
      expect(await s.get('keep_all', 1)).toEqual({ version: 1, content: 'one' });
      expect(await s.get('keep_all', 2)).toEqual({ version: 2, content: 'two' });
    }));

  it('concurrent saves with the same expectedVersion on one store: exactly one succeeds and the others reject with VersionConflict', () =>
    withStore(async (s) => {
      const results = await Promise.allSettled([0, 1, 2, 3, 4].map((i) => s.save('conc_one', 'x' + i, 0)));
      const ok = results.filter((r) => r.status === 'fulfilled');
      expect(ok.length).toBe(1);
      expect((ok[0] as PromiseFulfilledResult<number>).value).toBe(1);
      const failed = results.filter((r): r is PromiseRejectedResult => r.status === 'rejected');
      expect(failed.length).toBe(4);
      for (const f of failed) {
        expect(f.reason).toBeInstanceOf(VersionConflict);
        expect((f.reason as VersionConflict).current).toBe(1);
      }
    }));

  it('concurrent saves from three DocStore instances with the same expectedVersion: exactly one succeeds and the others reject with VersionConflict', async () => {
    const stores: DocStore[] = [];
    try {
      for (let i = 0; i < 3; i++) stores.push(await open());
      const results = await Promise.allSettled(stores.map((st, i) => st.save('conc_multi', 'v' + i, 0)));
      const ok = results.filter((r) => r.status === 'fulfilled');
      expect(ok.length).toBe(1);
      const failed = results.filter((r): r is PromiseRejectedResult => r.status === 'rejected');
      expect(failed.length).toBe(2);
      for (const f of failed) expect(f.reason).toBeInstanceOf(VersionConflict);
      const winner = results.findIndex((r) => r.status === 'fulfilled');
      expect(await stores[0].get('conc_multi')).toEqual({ version: 1, content: 'v' + winner });
    } finally {
      for (const st of stores) await st.close();
    }
  });

  it('empty strings, quotes, backslashes and newlines are stored and returned unchanged', () =>
    withStore(async (s) => {
      const tricky = `"quoted" and 'single' \\ and newline\n`;
      expect(await s.save('txt_empty', '', 0)).toBe(1);
      expect(await s.get('txt_empty')).toEqual({ version: 1, content: '' });
      expect(await s.save('txt_tricky', tricky, 0)).toBe(1);
      expect(await s.get('txt_tricky')).toEqual({ version: 1, content: tricky });
    }));

  it('non-ASCII text and emoji are stored and returned unchanged', () =>
    withStore(async (s) => {
      const text = 'Grüße, 東京 😀';
      expect(await s.save('txt_unicode', text, 0)).toBe(1);
      expect(await s.get('txt_unicode')).toEqual({ version: 1, content: text });
    }));

  it('saves to different documents are independent: both new documents resolve with version 1', () =>
    withStore(async (s) => {
      expect(await s.save('ind_a', 'a', 0)).toBe(1);
      expect(await s.save('ind_b', 'b', 0)).toBe(1);
    }));
});

describe('get', () => {
  it('get without a version returns the latest version as {version, content}', () =>
    withStore(async (s) => {
      await s.save('get_latest', 'first', 0);
      await s.save('get_latest', 'second', 1);
      expect(await s.get('get_latest')).toEqual({ version: 2, content: 'second' });
    }));

  it('get with a version returns that version as {version, content}', () =>
    withStore(async (s) => {
      await s.save('get_ver', 'first', 0);
      await s.save('get_ver', 'second', 1);
      expect(await s.get('get_ver', 1)).toEqual({ version: 1, content: 'first' });
    }));

  it('get of an unknown document resolves with null', () =>
    withStore(async (s) => {
      expect(await s.get('get_unknown')).toBeNull();
    }));

  it('get with a version that does not exist resolves with null', () =>
    withStore(async (s) => {
      await s.save('get_missing_ver', 'a', 0);
      await s.save('get_missing_ver', 'b', 1);
      expect(await s.get('get_missing_ver', 3)).toBeNull();
    }));
});

describe('history', () => {
  it('history lists all versions ascending with the content length in characters', () =>
    withStore(async (s) => {
      await s.save('hist_len', 'ab', 0);
      await s.save('hist_len', '', 1);
      await s.save('hist_len', 'a😀é', 2);
      expect(await s.history('hist_len')).toEqual([
        { version: 1, length: 2 },
        { version: 2, length: 0 },
        { version: 3, length: 3 },
      ]);
    }));

  it('history of an unknown document resolves with an empty array', () =>
    withStore(async (s) => {
      expect(await s.history('hist_unknown')).toEqual([]);
    }));

  it('an emoji counts as one character in history length', () =>
    withStore(async (s) => {
      await s.save('hist_emoji', '😀😀', 0);
      expect(await s.history('hist_emoji')).toEqual([{ version: 1, length: 2 }]);
    }));
});

describe('revert', () => {
  it('revert stores the content of the given version as a new version and resolves with its number', () =>
    withStore(async (s) => {
      await s.save('rev_basic', 'one', 0);
      await s.save('rev_basic', 'two', 1);
      expect(await s.revert('rev_basic', 1, 2)).toBe(3);
      expect(await s.get('rev_basic')).toEqual({ version: 3, content: 'one' });
    }));

  it('revert with a stale expectedVersion rejects with VersionConflict and stores nothing', () =>
    withStore(async (s) => {
      await s.save('rev_stale', 'one', 0);
      await s.save('rev_stale', 'two', 1);
      const err = await conflictOf(s.revert('rev_stale', 1, 1));
      expect(err.current).toBe(2);
      expect(await s.history('rev_stale')).toEqual([
        { version: 1, length: 3 },
        { version: 2, length: 3 },
      ]);
    }));

  it('revert to a version that does not exist rejects with RangeError and stores nothing', () =>
    withStore(async (s) => {
      await s.save('rev_missing', 'one', 0);
      await rangeErrorOf(s.revert('rev_missing', 7, 1));
      expect(await s.history('rev_missing')).toEqual([{ version: 1, length: 3 }]);
    }));

  it('a nonexistent target version gives RangeError even when expectedVersion is also wrong', () =>
    withStore(async (s) => {
      await s.save('rev_order', 'one', 0);
      const err = await rangeErrorOf(s.revert('rev_order', 9, 0));
      expect(err).toBeInstanceOf(RangeError);
    }));

  it('revert on an unknown document rejects with RangeError', () =>
    withStore(async (s) => {
      const err = await rangeErrorOf(s.revert('rev_unknown_doc', 1, 0));
      expect(err).toBeInstanceOf(RangeError);
      expect(await s.get('rev_unknown_doc')).toBeNull();
    }));

  it('after a revert the earlier versions are still readable unchanged', () =>
    withStore(async (s) => {
      await s.save('rev_keep', 'one', 0);
      await s.save('rev_keep', 'two', 1);
      expect(await s.revert('rev_keep', 1, 2)).toBe(3);
      expect(await s.get('rev_keep', 2)).toEqual({ version: 2, content: 'two' });
      expect(await s.get('rev_keep', 1)).toEqual({ version: 1, content: 'one' });
      expect((await s.history('rev_keep')).length).toBe(3);
    }));
});

describe('listDocs', () => {
  it('listDocs returns documents whose id starts with the prefix with their latest version, sorted by id', () =>
    withStore(async (s) => {
      await s.save('ord_c1', 'c', 0);
      await s.save('ord_a1', 'a', 0);
      await s.save('ord_a1', 'a2', 1);
      await s.save('ord_b1', 'b', 0);
      expect(await s.listDocs('ord_')).toEqual([
        { docId: 'ord_a1', latest: 2 },
        { docId: 'ord_b1', latest: 1 },
        { docId: 'ord_c1', latest: 1 },
      ]);
    }));

  it('listDocs with no matching document resolves with an empty array', () =>
    withStore(async (s) => {
      expect(await s.listDocs('nomatch_zz')).toEqual([]);
    }));

  it('listDocs treats % in the prefix literally', () =>
    withStore(async (s) => {
      await s.save('pct%a', 'x', 0);
      await s.save('pctxa', 'y', 0);
      expect(await s.listDocs('pct%')).toEqual([{ docId: 'pct%a', latest: 1 }]);
    }));

  it('listDocs treats _ in the prefix literally', () =>
    withStore(async (s) => {
      await s.save('usc_a', 'x', 0);
      await s.save('uscXa', 'y', 0);
      expect(await s.listDocs('usc_')).toEqual([{ docId: 'usc_a', latest: 1 }]);
    }));

  it('listDocs reports the latest version after further saves', () =>
    withStore(async (s) => {
      await s.save('lat_q', 'a', 0);
      await s.save('lat_q', 'b', 1);
      expect(await s.listDocs('lat_q')).toEqual([{ docId: 'lat_q', latest: 2 }]);
    }));
});

describe('close', () => {
  it('close resolves without error', async () => {
    const s = await open();
    await expect(s.close()).resolves.toBeUndefined();
  });
});

describe('VersionConflict', () => {
  it('a VersionConflict is an Error and carries the public field current', () =>
    withStore(async (s) => {
      await s.save('vc_fields', 'a', 0);
      const err = await conflictOf(s.save('vc_fields', 'b', 0));
      expect(err).toBeInstanceOf(Error);
      expect(err).toBeInstanceOf(VersionConflict);
      expect(typeof err.current).toBe('number');
      expect(err.current).toBe(1);
    }));
});
