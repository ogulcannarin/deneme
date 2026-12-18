import { describe, it, expect, beforeAll, afterAll } from 'vitest';
import { StockStore } from './r8_stock';
import { DATABASE_URL } from './sandbox_services';

const k = (name: string): string => 'r8-' + name;

let store: StockStore;

beforeAll(async () => {
  store = new StockStore(DATABASE_URL);
  await store.init();
});

afterAll(async () => {
  await store.close();
});

describe('stok deposu', () => {
  it('init tabloyu oluşturur, değer döndürmez ve ikinci çağrıda hata vermez', async () => {
    const first = await store.init();
    expect(first).toBeUndefined();
    await expect(store.init()).resolves.toBeUndefined();
    await store.setStock(k('init'), 4);
    expect(await store.getStock(k('init'))).toBe(4);
  });

  it('setStock ürünü ekler ve getStock aynı miktarı döndürür', async () => {
    await store.setStock(k('add'), 12);
    expect(await store.getStock(k('add'))).toBe(12);
  });

  it('setStock var olan ürünün miktarını üzerine yazar', async () => {
    await store.setStock(k('overwrite'), 5);
    await store.setStock(k('overwrite'), 9);
    expect(await store.getStock(k('overwrite'))).toBe(9);
  });

  it('bilinmeyen ürünün stoğu getStock ile 0 döner', async () => {
    expect(await store.getStock(k('never-set'))).toBe(0);
  });

  it('getStock miktarı sayı (number) olarak döndürür', async () => {
    await store.setStock(k('type'), 3);
    const value = await store.getStock(k('type'));
    expect(typeof value).toBe('number');
    expect(value).toBe(3);
  });

  it('setStock miktarı 0 yapabilir ve getStock 0 döner', async () => {
    await store.setStock(k('zero'), 6);
    await store.setStock(k('zero'), 0);
    expect(await store.getStock(k('zero'))).toBe(0);
  });

  it('reserve tüm satırlar karşılanabiliyorsa hepsinin stoğunu düşer ve true döner', async () => {
    await store.setStock(k('all-a'), 10);
    await store.setStock(k('all-b'), 4);
    const ok = await store.reserve([
      { sku: k('all-a'), qty: 3 },
      { sku: k('all-b'), qty: 4 },
    ]);
    expect(ok).toBe(true);
    expect(await store.getStock(k('all-a'))).toBe(7);
    expect(await store.getStock(k('all-b'))).toBe(0);
  });

  it('reserve istenen miktar tam stoka eşitse true döner ve stok 0 olur', async () => {
    await store.setStock(k('exact'), 5);
    expect(await store.reserve([{ sku: k('exact'), qty: 5 }])).toBe(true);
    expect(await store.getStock(k('exact'))).toBe(0);
  });

  it('reserve bir satır yetersizse false döner ve hiçbir stok değişmez', async () => {
    await store.setStock(k('short-a'), 10);
    await store.setStock(k('short-b'), 2);
    const ok = await store.reserve([
      { sku: k('short-a'), qty: 4 },
      { sku: k('short-b'), qty: 3 },
    ]);
    expect(ok).toBe(false);
    expect(await store.getStock(k('short-a'))).toBe(10);
    expect(await store.getStock(k('short-b'))).toBe(2);
  });

  it('reserve bilinmeyen bir ürün içeriyorsa false döner ve diğer satırların stoğu değişmez', async () => {
    await store.setStock(k('unk-a'), 8);
    const ok = await store.reserve([
      { sku: k('unk-a'), qty: 2 },
      { sku: k('unk-missing'), qty: 1 },
    ]);
    expect(ok).toBe(false);
    expect(await store.getStock(k('unk-a'))).toBe(8);
    expect(await store.getStock(k('unk-missing'))).toBe(0);
  });

  it('aynı ürün birden çok satırdaysa miktarlar toplanır ve toplam yetersizse false döner', async () => {
    await store.setStock(k('sum-fail'), 5);
    const ok = await store.reserve([
      { sku: k('sum-fail'), qty: 3 },
      { sku: k('sum-fail'), qty: 3 },
    ]);
    expect(ok).toBe(false);
    expect(await store.getStock(k('sum-fail'))).toBe(5);
  });

  it('aynı ürünün toplamı stoğa eşitse reserve true döner ve stok toplam kadar düşer', async () => {
    await store.setStock(k('sum-ok'), 5);
    const ok = await store.reserve([
      { sku: k('sum-ok'), qty: 2 },
      { sku: k('sum-ok'), qty: 3 },
    ]);
    expect(ok).toBe(true);
    expect(await store.getStock(k('sum-ok'))).toBe(0);
  });

  it('qty 0 olan satır için reserve false döner ve hiçbir şey değişmez', async () => {
    await store.setStock(k('q-zero'), 4);
    await store.setStock(k('q-zero-b'), 4);
    const ok = await store.reserve([
      { sku: k('q-zero'), qty: 1 },
      { sku: k('q-zero-b'), qty: 0 },
    ]);
    expect(ok).toBe(false);
    expect(await store.getStock(k('q-zero'))).toBe(4);
    expect(await store.getStock(k('q-zero-b'))).toBe(4);
  });

  it('qty negatif olan satır için reserve false döner ve hiçbir şey değişmez', async () => {
    await store.setStock(k('q-neg'), 4);
    const ok = await store.reserve([{ sku: k('q-neg'), qty: -1 }]);
    expect(ok).toBe(false);
    expect(await store.getStock(k('q-neg'))).toBe(4);
  });

  it('qty tam sayı olmayan (1.5) satır için reserve false döner ve hiçbir şey değişmez', async () => {
    await store.setStock(k('q-frac'), 4);
    const ok = await store.reserve([{ sku: k('q-frac'), qty: 1.5 }]);
    expect(ok).toBe(false);
    expect(await store.getStock(k('q-frac'))).toBe(4);
  });

  it('boş satır listesi için reserve true döner ve stok değişmez', async () => {
    await store.setStock(k('empty'), 7);
    expect(await store.reserve([])).toBe(true);
    expect(await store.getStock(k('empty'))).toBe(7);
  });

  it('veri bir StockStore örneğinden aynı veritabanı URL ile açılan başka örnekte görülür', async () => {
    await store.setStock(k('shared'), 11);
    const other = new StockStore(DATABASE_URL);
    try {
      expect(await other.getStock(k('shared'))).toBe(11);
    } finally {
      await other.close();
    }
  });

  it('bir örnekte yapılan rezervasyon başka örnekte getStock ile görülür', async () => {
    await store.setStock(k('cross'), 6);
    const other = new StockStore(DATABASE_URL);
    try {
      expect(await other.reserve([{ sku: k('cross'), qty: 4 }])).toBe(true);
      expect(await store.getStock(k('cross'))).toBe(2);
    } finally {
      await other.close();
    }
  });

  it('aynı örnekte eşzamanlı 20 rezervasyon stoğu eksiye düşürmez ve tam stok kadar başarılı olur', async () => {
    await store.setStock(k('conc-same'), 10);
    const results = await Promise.all(
      Array.from({ length: 20 }, () => store.reserve([{ sku: k('conc-same'), qty: 1 }])),
    );
    const successes = results.filter((r) => r === true).length;
    expect(successes).toBe(10);
    expect(await store.getStock(k('conc-same'))).toBe(0);
  });

  it('farklı örneklerden eşzamanlı rezervasyonlar stoğu aşmaz ve eksiye düşürmez', async () => {
    await store.setStock(k('conc-multi'), 7);
    const stores = [0, 1, 2].map(() => new StockStore(DATABASE_URL));
    try {
      const results = await Promise.all(
        Array.from({ length: 10 }, (_, i) =>
          stores[i % 3].reserve([{ sku: k('conc-multi'), qty: 1 }]),
        ),
      );
      const successes = results.filter((r) => r === true).length;
      expect(successes).toBe(7);
      const left = await store.getStock(k('conc-multi'));
      expect(left).toBe(0);
    } finally {
      await Promise.all(stores.map((s) => s.close()));
    }
  });

  it('eşzamanlı karışık miktarlı rezervasyonlarda rezerve edilen toplam mevcut stoğu aşmaz', async () => {
    await store.setStock(k('conc-mix'), 10);
    const results = await Promise.all(
      Array.from({ length: 5 }, () => store.reserve([{ sku: k('conc-mix'), qty: 3 }])),
    );
    const successes = results.filter((r) => r === true).length;
    expect(successes).toBe(3);
    expect(await store.getStock(k('conc-mix'))).toBe(1);
  });

  it('close bağlantıları kapatır ve değer döndürmez (undefined çözülür)', async () => {
    const temp = new StockStore(DATABASE_URL);
    await temp.init();
    await expect(temp.close()).resolves.toBeUndefined();
  });
});
