import { describe, it, expect } from 'vitest';
import { UserStore, DuplicateEmailError } from './r8_user_store';
import { DATABASE_URL } from './sandbox_services';

let seq = 0;
const uniq = (tag: string): string => {
  seq += 1;
  return `${tag}${seq}@Example.com`;
};

async function fresh(): Promise<UserStore> {
  const store = new UserStore(DATABASE_URL);
  await store.init();
  return store;
}

describe('init', () => {
  it('init() Promise<void> döndürür, tabloyu oluşturur ve ardından register çalışır', async () => {
    const store = new UserStore(DATABASE_URL);
    try {
      const result = await store.init();
      expect(result).toBeUndefined();
      const user = await store.register(uniq('init'), 'Ayşe');
      expect(user.name).toBe('Ayşe');
    } finally {
      await store.close();
    }
  });

  it('Aynı veritabanında birden çok örnek init() işlemini sırayla hatasız çağırabilir', async () => {
    const a = new UserStore(DATABASE_URL);
    const b = new UserStore(DATABASE_URL);
    const c = new UserStore(DATABASE_URL);
    try {
      await expect(a.init()).resolves.toBeUndefined();
      await expect(b.init()).resolves.toBeUndefined();
      await expect(c.init()).resolves.toBeUndefined();
    } finally {
      await a.close();
      await b.close();
      await c.close();
    }
  });
});

describe('kayıt ve arama', () => {
  it('register e-postayı küçük harfe çevirip { id, email, name } döndürür', async () => {
    const store = await fresh();
    try {
      const user = await store.register('Ali.Veli@EXAMPLE.com', 'Ali Veli');
      expect(user.email).toBe('ali.veli@example.com');
      expect(user.name).toBe('Ali Veli');
      expect(Object.keys(user).sort()).toEqual(['email', 'id', 'name']);
    } finally {
      await store.close();
    }
  });

  it('register dönen id pozitif bir tam sayıdır', async () => {
    const store = await fresh();
    try {
      const user = await store.register(uniq('pos'), 'Pozitif');
      expect(typeof user.id).toBe('number');
      expect(Number.isInteger(user.id)).toBe(true);
      expect(user.id).toBeGreaterThan(0);
    } finally {
      await store.close();
    }
  });

  it('findByEmail harf büyüklüğünden bağımsız eşleşir ve kayıtlı kullanıcıyı { id, email, name } olarak döndürür', async () => {
    const store = await fresh();
    try {
      const created = await store.register('Mixed.Case@Example.org', 'Mehmet');
      const found = await store.findByEmail('MIXED.case@example.ORG');
      expect(found).toEqual({
        id: created.id,
        email: 'mixed.case@example.org',
        name: 'Mehmet',
      });
    } finally {
      await store.close();
    }
  });

  it('findByEmail bilinmeyen bir e-posta için undefined döner', async () => {
    const store = await fresh();
    try {
      const found = await store.findByEmail(uniq('nobody'));
      expect(found).toBeUndefined();
    } finally {
      await store.close();
    }
  });

  it('iki farklı e-posta için register ayrı ve farklı id değerleri döndürür', async () => {
    const store = await fresh();
    try {
      const first = await store.register(uniq('first'), 'Bir');
      const second = await store.register(uniq('second'), 'İki');
      expect(second.id).not.toBe(first.id);
      expect(second.name).toBe('İki');
    } finally {
      await store.close();
    }
  });
});

describe('tekrarlanan e-posta', () => {
  it('aynı e-posta harf büyüklüğü farklı olarak tekrar kaydedilirse DuplicateEmailError ile reddedilir', async () => {
    const store = await fresh();
    try {
      const email = uniq('dup');
      await store.register(email, 'Birinci');
      await expect(store.register(email.toUpperCase(), 'İkinci')).rejects.toBeInstanceOf(DuplicateEmailError);
    } finally {
      await store.close();
    }
  });

  it('reddedilen tekrar kaydı mevcut kaydı değiştirmez', async () => {
    const store = await fresh();
    try {
      const email = uniq('keep');
      const original = await store.register(email, 'Orijinal');
      await expect(store.register(email.toUpperCase(), 'Değişmiş')).rejects.toBeInstanceOf(DuplicateEmailError);
      const found = await store.findByEmail(email);
      expect(found).toEqual({ id: original.id, email: email.toLowerCase(), name: 'Orijinal' });
    } finally {
      await store.close();
    }
  });

  it('başka bir UserStore örneği aynı e-postayı tekrar kaydederse DuplicateEmailError alır', async () => {
    const a = await fresh();
    const b = await fresh();
    try {
      const email = uniq('other');
      await a.register(email, 'Örnek A');
      await expect(b.register(email, 'Örnek B')).rejects.toBeInstanceOf(DuplicateEmailError);
    } finally {
      await a.close();
      await b.close();
    }
  });

  it('DuplicateEmailError bir Error alt sınıfıdır ve name değeri DuplicateEmailError’dır', async () => {
    const store = await fresh();
    try {
      const email = uniq('errtype');
      await store.register(email, 'Hata');
      let caught: unknown;
      try {
        await store.register(email, 'Hata2');
      } catch (e) {
        caught = e;
      }
      expect(caught).toBeInstanceOf(DuplicateEmailError);
      expect(caught).toBeInstanceOf(Error);
      expect((caught as Error).name).toBe('DuplicateEmailError');
    } finally {
      await store.close();
    }
  });
});

describe('kalıcılık', () => {
  it('kayıt kapatıldıktan sonra aynı veritabanını kullanan başka bir örnekte bulunur', async () => {
    const first = await fresh();
    const email = uniq('persist');
    const created = await first.register(email, 'Kalıcı');
    await first.close();

    const second = await fresh();
    try {
      const found = await second.findByEmail(email);
      expect(found).toEqual({ id: created.id, email: email.toLowerCase(), name: 'Kalıcı' });
    } finally {
      await second.close();
    }
  });
});

describe('eşzamanlı kayıt', () => {
  it('aynı e-posta aynı örnekte eşzamanlı kaydedilirse yalnız biri başarılı olur, diğerleri DuplicateEmailError alır', async () => {
    const store = await fresh();
    try {
      const email = uniq('race');
      const results = await Promise.allSettled([
        store.register(email, 'A'),
        store.register(email.toUpperCase(), 'B'),
        store.register(email, 'C'),
        store.register(email, 'D'),
        store.register(email, 'E'),
      ]);
      const fulfilled = results.filter((r) => r.status === 'fulfilled');
      const rejected = results.filter((r) => r.status === 'rejected') as PromiseRejectedResult[];
      expect(fulfilled.length).toBe(1);
      expect(rejected.length).toBe(4);
      for (const r of rejected) {
        expect(r.reason).toBeInstanceOf(DuplicateEmailError);
      }
    } finally {
      await store.close();
    }
  });

  it('aynı e-posta farklı örneklerden eşzamanlı kaydedilirse yalnız biri başarılı olur, diğerleri DuplicateEmailError alır', async () => {
    const stores = [await fresh(), await fresh(), await fresh()];
    try {
      const email = uniq('multi');
      const results = await Promise.allSettled(
        stores.map((s, i) => s.register(i % 2 === 0 ? email : email.toUpperCase(), `Örnek ${i}`)),
      );
      const fulfilled = results.filter((r) => r.status === 'fulfilled');
      const rejected = results.filter((r) => r.status === 'rejected') as PromiseRejectedResult[];
      expect(fulfilled.length).toBe(1);
      expect(rejected.length).toBe(2);
      for (const r of rejected) {
        expect(r.reason).toBeInstanceOf(DuplicateEmailError);
      }
    } finally {
      for (const s of stores) {
        await s.close();
      }
    }
  });
});

describe('close', () => {
  it('close() Promise<void> döndürür ve bağlantıları kapatır', async () => {
    const store = await fresh();
    await store.register(uniq('closing'), 'Kapanan');
    await expect(store.close()).resolves.toBeUndefined();
  });
});
