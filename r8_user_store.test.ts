import { describe, it, expect } from 'vitest';
import { UserStore, DuplicateEmailError } from './r8_user_store';
import { DATABASE_URL } from './sandbox_services';

async function withStore<T>(fn: (s: UserStore) => Promise<T>): Promise<T> {
  const s = new UserStore(DATABASE_URL);
  try {
    await s.init();
    return await fn(s);
  } finally {
    await s.close();
  }
}

describe('UserStore', () => {
  it('init, PostgreSQL tablosunu yoksa oluşturur ve ardından kayıt yapılabilir', async () => {
    await withStore(async (s) => {
      const u = await s.register('r8-table@example.com', 'Tablo');
      expect(u.email).toBe('r8-table@example.com');
    });
  });

  it('init aynı örnekte art arda çağrıldığında hata vermez', async () => {
    const s = new UserStore(DATABASE_URL);
    try {
      await s.init();
      await s.init();
      await s.init();
      const u = await s.register('r8-init-repeat@example.com', 'Ali');
      expect(u.name).toBe('Ali');
    } finally {
      await s.close();
    }
  });

  it('init farklı UserStore örnekleri tarafından sırayla aynı veritabanında çağrılabilir', async () => {
    const a = new UserStore(DATABASE_URL);
    const b = new UserStore(DATABASE_URL);
    try {
      await a.init();
      await b.init();
      await a.init();
      await b.init();
      const u = await b.register('r8-init-two@example.com', 'Veli');
      expect(u.email).toBe('r8-init-two@example.com');
    } finally {
      await a.close();
      await b.close();
    }
  });

  it('register e-postayı küçük harfe çevirerek ve adı verildiği gibi içeren { id, email, name } döndürür', async () => {
    await withStore(async (s) => {
      const u = await s.register('Ann.Lee@Example.COM', 'Ann Lee');
      expect(u.email).toBe('ann.lee@example.com');
      expect(u.name).toBe('Ann Lee');
    });
  });

  it('register ile kaydedilen e-posta findByEmail ile küçük harfle bulunur ve küçük harfli e-posta döner', async () => {
    await withStore(async (s) => {
      await s.register('Store@Example.com', 'Mağaza');
      const found = await s.findByEmail('store@example.com');
      expect(found?.email).toBe('store@example.com');
      expect(found?.name).toBe('Mağaza');
    });
  });

  it('findByEmail büyük/küçük harf fark etmeksizin aynı kullanıcıyı bulur', async () => {
    await withStore(async (s) => {
      const u = await s.register('bob.case@example.com', 'Bob');
      const upper = await s.findByEmail('BOB.CASE@EXAMPLE.COM');
      const mixed = await s.findByEmail('Bob.Case@Example.Com');
      expect(upper?.id).toBe(u.id);
      expect(mixed?.id).toBe(u.id);
    });
  });

  it('aynı e-posta ikinci kez kaydedilirse register DuplicateEmailError ile reddedilir', async () => {
    await withStore(async (s) => {
      await s.register('dup1@example.com', 'Bir');
      await expect(s.register('dup1@example.com', 'İki')).rejects.toBeInstanceOf(DuplicateEmailError);
    });
  });

  it('harf büyüklüğü farklı aynı e-posta ikinci kez kaydedilirse DuplicateEmailError ile reddedilir', async () => {
    await withStore(async (s) => {
      await s.register('dup2@example.com', 'Bir');
      await expect(s.register('DUP2@Example.com', 'İki')).rejects.toBeInstanceOf(DuplicateEmailError);
    });
  });

  it('reddedilen tekrar kayıt mevcut kaydı değiştirmez', async () => {
    await withStore(async (s) => {
      const original = await s.register('keep@example.com', 'Özgün');
      await expect(s.register('KEEP@example.com', 'Yeni Ad')).rejects.toBeInstanceOf(DuplicateEmailError);
      const after = await s.findByEmail('keep@example.com');
      expect(after?.id).toBe(original.id);
      expect(after?.name).toBe('Özgün');
      expect(after?.email).toBe('keep@example.com');
    });
  });

  it('aynı örnekte aynı e-postanın eş zamanlı kayıtlarından yalnız biri başarılı olur, diğeri DuplicateEmailError alır', async () => {
    await withStore(async (s) => {
      const results = await Promise.allSettled([
        s.register('race1@example.com', 'A'),
        s.register('RACE1@example.com', 'B'),
      ]);
      const ok = results.filter((r) => r.status === 'fulfilled');
      const failed = results.filter((r) => r.status === 'rejected') as PromiseRejectedResult[];
      expect(ok).toHaveLength(1);
      expect(failed).toHaveLength(1);
      expect(failed[0].reason).toBeInstanceOf(DuplicateEmailError);
    });
  });

  it('farklı UserStore örneklerinden eş zamanlı aynı e-posta kaydında yalnız biri başarılı olur', async () => {
    const a = new UserStore(DATABASE_URL);
    const b = new UserStore(DATABASE_URL);
    try {
      await a.init();
      await b.init();
      const results = await Promise.allSettled([
        a.register('race2@example.com', 'A'),
        b.register('race2@example.com', 'B'),
      ]);
      const ok = results.filter((r) => r.status === 'fulfilled');
      const failed = results.filter((r) => r.status === 'rejected') as PromiseRejectedResult[];
      expect(ok).toHaveLength(1);
      expect(failed).toHaveLength(1);
      expect(failed[0].reason).toBeInstanceOf(DuplicateEmailError);
    } finally {
      await a.close();
      await b.close();
    }
  });

  it('dört farklı örnekten eş zamanlı aynı e-posta kaydında tam bir kayıt başarılı olur, diğerleri DuplicateEmailError alır', async () => {
    const stores = [0, 1, 2, 3].map(() => new UserStore(DATABASE_URL));
    try {
      for (const s of stores) await s.init();
      const results = await Promise.allSettled(
        stores.map((s, i) => s.register('race4@example.com', 'N' + i)),
      );
      const ok = results.filter((r) => r.status === 'fulfilled');
      const failed = results.filter((r) => r.status === 'rejected') as PromiseRejectedResult[];
      expect(ok).toHaveLength(1);
      expect(failed).toHaveLength(3);
      for (const f of failed) {
        expect(f.reason).toBeInstanceOf(DuplicateEmailError);
      }
    } finally {
      for (const s of stores) await s.close();
    }
  });

  it('findByEmail kayıtlı olmayan bir e-posta için undefined döner', async () => {
    await withStore(async (s) => {
      const found = await s.findByEmail('nobody-r8@example.com');
      expect(found).toBeUndefined();
    });
  });

  it('register dönen id pozitif bir tam sayıdır', async () => {
    await withStore(async (s) => {
      const u = await s.register('idcheck@example.com', 'Id');
      expect(typeof u.id).toBe('number');
      expect(Number.isInteger(u.id)).toBe(true);
      expect(u.id).toBeGreaterThan(0);
    });
  });

  it('DuplicateEmailError, mesajı korunan bir Error alt sınıfıdır', () => {
    const err = new DuplicateEmailError('taken');
    expect(err).toBeInstanceOf(Error);
    expect(err).toBeInstanceOf(DuplicateEmailError);
    expect(err.message).toBe('taken');
  });

  it('kaydedilen kullanıcı başka bir UserStore örneğinden de PostgreSQL üzerinden bulunur', async () => {
    const a = new UserStore(DATABASE_URL);
    await a.init();
    const saved = await a.register('persist@example.com', 'Kalıcı');
    await a.close();
    const b = new UserStore(DATABASE_URL);
    try {
      await b.init();
      const found = await b.findByEmail('PERSIST@example.com');
      expect(found?.id).toBe(saved.id);
      expect(found?.name).toBe('Kalıcı');
    } finally {
      await b.close();
    }
  });

  it('close bağlantıları kapatır ve undefined ile tamamlanır', async () => {
    const s = new UserStore(DATABASE_URL);
    await s.init();
    const result = await s.close();
    expect(result).toBeUndefined();
  });
});
