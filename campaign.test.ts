import { describe, it, expect, beforeAll, afterAll } from 'vitest';
import pg from 'pg';
import { DATABASE_URL } from './sandbox_services';
import { createCampaign, join, withdraw, settle, getCampaign } from './campaign';

const DEADLINE = new Date('2030-01-01T00:00:00Z');
const BEFORE = new Date('2029-12-31T00:00:00Z');
const AFTER = new Date('2030-01-02T00:00:00Z');

let pool: pg.Pool;
beforeAll(() => { pool = new pg.Pool({ connectionString: DATABASE_URL }); });
afterAll(async () => { await pool.end(); });

async function campaign(over: Partial<{ title: string; unitPrice: number; discountPercent: number; minParticipants: number; stock: number; deadline: Date }> = {}): Promise<number> {
  return createCampaign(pool, { title: 'Kalem', unitPrice: 100, discountPercent: 20, minParticipants: 3, stock: 10, deadline: DEADLINE, ...over });
}

describe('kampanya oluşturma ve bilgi', () => {
  it('createCampaign yeni kampanyanın kimliğini sayı olarak döndürür ve kampanya açık başlar', async () => {
    const id = await campaign();
    expect(Number.isInteger(id)).toBe(true);
    const v = await getCampaign(pool, id);
    expect(v.id).toBe(id);
    expect(v.status).toBe('open');
    expect(v.participants).toEqual([]);
    expect(v.refunded).toEqual([]);
  });

  it('getCampaign stok ve minimum katılımcı sayısını oluşturulduğu gibi saklar', async () => {
    const id = await campaign({ stock: 7, minParticipants: 2 });
    const v = await getCampaign(pool, id);
    expect(v.stock).toBe(7);
    expect(v.minParticipants).toBe(2);
  });
});

describe('katılım', () => {
  it('ilk katılım joined döndürür ve katılımcıyı listeye ekler', async () => {
    const id = await campaign();
    expect(await join(pool, id, 'a', BEFORE)).toBe('joined');
    expect((await getCampaign(pool, id)).participants).toEqual(['a']);
  });

  it('stok kadar katılım kabul edilir, stok dolunca yeni katılım sold_out döner ve listeye eklenmez', async () => {
    const id = await campaign({ stock: 2 });
    expect(await join(pool, id, 'a', BEFORE)).toBe('joined');
    expect(await join(pool, id, 'b', BEFORE)).toBe('joined');
    expect(await join(pool, id, 'c', BEFORE)).toBe('sold_out');
    expect((await getCampaign(pool, id)).participants).toHaveLength(2);
  });

  it('stok 1 iken ikinci katılım sold_out döner (stok sınırının kendisi kabul edilir)', async () => {
    const id = await campaign({ stock: 1 });
    expect(await join(pool, id, 'a', BEFORE)).toBe('joined');
    expect(await join(pool, id, 'b', BEFORE)).toBe('sold_out');
  });

  it('minimuma ulaşıldıktan sonra da stok doluncaya kadar katılım kabul edilir', async () => {
    const id = await campaign({ stock: 5, minParticipants: 2 });
    expect(await join(pool, id, 'a', BEFORE)).toBe('joined');
    expect(await join(pool, id, 'b', BEFORE)).toBe('joined');
    expect(await join(pool, id, 'c', BEFORE)).toBe('joined');
    expect((await getCampaign(pool, id)).participants).toHaveLength(3);
  });

  it('süre dolduktan sonra katılım closed döner ve katılımcı eklenmez', async () => {
    const id = await campaign();
    expect(await join(pool, id, 'a', AFTER)).toBe('closed');
    expect((await getCampaign(pool, id)).participants).toEqual([]);
  });

  it('eşzamanlı 10 katılımdan stok 3 iken tam 3 tanesi joined olur, katılımcı sayısı stoğu aşmaz', async () => {
    const id = await campaign({ stock: 3, minParticipants: 1 });
    const results = await Promise.all(Array.from({ length: 10 }, (_, i) => join(pool, id, `u${i}`, BEFORE)));
    expect(results.filter((r) => r === 'joined')).toHaveLength(3);
    expect(results.filter((r) => r === 'sold_out')).toHaveLength(7);
    expect((await getCampaign(pool, id)).participants).toHaveLength(3);
  });

  it('eşzamanlı katılım ve çekilmeler birbirini bozmaz: sonuçlar ve katılımcı listesi tutarlı kalır', async () => {
    const id = await campaign({ stock: 50, minParticipants: 1 });
    for (let i = 0; i < 10; i++) {
      expect(await join(pool, id, `u${i}`, BEFORE)).toBe('joined');
    }
    const res = await Promise.all([
      ...Array.from({ length: 10 }, (_, i) => join(pool, id, `v${i}`, BEFORE)),
      ...Array.from({ length: 5 }, (_, i) => withdraw(pool, id, `u${i}`, BEFORE)),
    ]);
    expect(res.slice(0, 10).every((r) => r === 'joined')).toBe(true);
    expect(res.slice(10).every((r) => r === true)).toBe(true);
    const expected = [
      ...Array.from({ length: 5 }, (_, i) => `u${i + 5}`),
      ...Array.from({ length: 10 }, (_, i) => `v${i}`),
    ].sort();
    const v = await getCampaign(pool, id);
    expect([...v.participants].sort()).toEqual(expected);
  });

  it('aynı kullanıcının eşzamanlı iki çekilmesinden yalnız biri true döner', async () => {
    const id = await campaign({ minParticipants: 1 });
    expect(await join(pool, id, 'a', BEFORE)).toBe('joined');
    const res = await Promise.all([withdraw(pool, id, 'a', BEFORE), withdraw(pool, id, 'a', BEFORE)]);
    expect(res.filter((r) => r === true)).toHaveLength(1);
    expect((await getCampaign(pool, id)).participants).toEqual([]);
  });
});

describe('minimum, indirim ve settle', () => {
  it('minimum sayıya ulaşılınca süre dolduktan sonra settle discount_active döner ve tüm katılımcılar aynı indirimli fiyatı alır', async () => {
    const id = await campaign({ minParticipants: 3, unitPrice: 100, discountPercent: 20 });
    await join(pool, id, 'a', BEFORE);
    await join(pool, id, 'b', BEFORE);
    await join(pool, id, 'c', BEFORE);
    const r = await settle(pool, id, AFTER);
    expect(r.status).toBe('discount_active');
    expect(r.pricePerParticipant).toBeCloseTo(80, 6);
    expect([...r.participants].sort()).toEqual(['a', 'b', 'c']);
  });

  it('indirimli fiyat birim fiyat * (1 - indirim yüzdesi / 100) ile hesaplanır', async () => {
    const id = await campaign({ minParticipants: 1, unitPrice: 250, discountPercent: 10 });
    await join(pool, id, 'a', BEFORE);
    const r = await settle(pool, id, AFTER);
    expect(r.status).toBe('discount_active');
    expect(r.pricePerParticipant).toBeCloseTo(225, 6);
  });

  it('minimum tam sayıda katılımcıyla indirim aktif olur; bir eksikle olmaz', async () => {
    const enough = await campaign({ minParticipants: 3 });
    for (const u of ['a', 'b', 'c']) await join(pool, enough, u, BEFORE);
    expect((await settle(pool, enough, AFTER)).status).toBe('discount_active');

    const short = await campaign({ minParticipants: 3 });
    for (const u of ['a', 'b']) await join(pool, short, u, BEFORE);
    expect((await settle(pool, short, AFTER)).status).toBe('refunded');
  });

  it('süre dolmadan settle open döner, fiyat null ve hiçbir iade yazılmaz', async () => {
    const id = await campaign({ minParticipants: 3 });
    await join(pool, id, 'a', BEFORE);
    const r = await settle(pool, id, BEFORE);
    expect(r.status).toBe('open');
    expect(r.pricePerParticipant).toBeNull();
    expect(r.participants).toEqual(['a']);
    expect((await getCampaign(pool, id)).refunded).toEqual([]);
  });

  it('süre dolmadan minimum sağlansa bile settle open döner', async () => {
    const id = await campaign({ minParticipants: 2 });
    await join(pool, id, 'a', BEFORE);
    await join(pool, id, 'b', BEFORE);
    expect((await settle(pool, id, BEFORE)).status).toBe('open');
  });

  it('settle çağrılmadan süre dolsa bile kampanya kendiliğinden kapanmaz', async () => {
    const id = await campaign({ minParticipants: 3 });
    await join(pool, id, 'a', BEFORE);
    expect(await join(pool, id, 'b', AFTER)).toBe('closed');
    const v = await getCampaign(pool, id);
    expect(v.status).toBe('open');
    expect(v.refunded).toEqual([]);
  });

  it('süre dolduktan sonra settle tekrar çağrılınca ilk sonuçla aynı sonucu döner', async () => {
    const won = await campaign({ minParticipants: 2 });
    await join(pool, won, 'a', BEFORE);
    await join(pool, won, 'b', BEFORE);
    const first = await settle(pool, won, AFTER);
    expect(await settle(pool, won, AFTER)).toEqual(first);

    const lost = await campaign({ minParticipants: 2 });
    await join(pool, lost, 'a', BEFORE);
    const firstLost = await settle(pool, lost, AFTER);
    expect(await settle(pool, lost, AFTER)).toEqual(firstLost);
  });
});

describe('süre sonu iade', () => {
  it('süre dolup minimum sağlanmazsa settle refunded döner, fiyat null ve kalan her katılımcı refunded olur', async () => {
    const id = await campaign({ minParticipants: 3 });
    await join(pool, id, 'a', BEFORE);
    await join(pool, id, 'b', BEFORE);
    const r = await settle(pool, id, AFTER);
    expect(r.status).toBe('refunded');
    expect(r.pricePerParticipant).toBeNull();
    const v = await getCampaign(pool, id);
    expect(v.status).toBe('refunded');
    expect([...v.refunded].sort()).toEqual(['a', 'b']);
  });

  it('çekilme sonrası kalan katılımcı sayısı minimumun altındaysa iade yapılır, ilk anda minimum sağlanmış olsa bile', async () => {
    const id = await campaign({ minParticipants: 2 });
    await join(pool, id, 'a', BEFORE);
    await join(pool, id, 'b', BEFORE);
    expect(await withdraw(pool, id, 'a', BEFORE)).toBe(true);
    const r = await settle(pool, id, AFTER);
    expect(r.status).toBe('refunded');
    expect(r.pricePerParticipant).toBeNull();
    expect(r.participants).toEqual(['b']);
    const v = await getCampaign(pool, id);
    expect(v.refunded).toContain('b');
  });

  it('çekilmeye rağmen kalan katılımcı sayısı minimuma eşit veya üstündeyse indirim aktif olur', async () => {
    const id = await campaign({ minParticipants: 2 });
    await join(pool, id, 'a', BEFORE);
    await join(pool, id, 'b', BEFORE);
    await join(pool, id, 'c', BEFORE);
    expect(await withdraw(pool, id, 'a', BEFORE)).toBe(true);
    const r = await settle(pool, id, AFTER);
    expect(r.status).toBe('discount_active');
    expect(r.participants).toHaveLength(2);
  });
});

describe('vazgeçme', () => {
  it('süre dolmadan katılımcı çekilebilir: withdraw true döner ve katılımcı listeden çıkar', async () => {
    const id = await campaign();
    await join(pool, id, 'a', BEFORE);
    await join(pool, id, 'b', BEFORE);
    expect(await withdraw(pool, id, 'a', BEFORE)).toBe(true);
    expect((await getCampaign(pool, id)).participants).toEqual(['b']);
  });

  it('minimuma ulaşılıp indirim geçerli olduktan sonra da çekilme kabul edilir', async () => {
    const id = await campaign({ minParticipants: 2 });
    await join(pool, id, 'a', BEFORE);
    await join(pool, id, 'b', BEFORE);
    await join(pool, id, 'c', BEFORE);
    expect(await withdraw(pool, id, 'a', BEFORE)).toBe(true);
    expect([...(await getCampaign(pool, id)).participants].sort()).toEqual(['b', 'c']);
  });

  it('süre dolduktan sonra çekilme false döner ve katılımcı listede kalır', async () => {
    const id = await campaign();
    await join(pool, id, 'a', BEFORE);
    expect(await withdraw(pool, id, 'a', AFTER)).toBe(false);
    expect((await getCampaign(pool, id)).participants).toEqual(['a']);
  });

  it('kampanyada olmayan kullanıcının çekilmesi false döner ve listeyi değiştirmez', async () => {
    const id = await campaign();
    await join(pool, id, 'a', BEFORE);
    expect(await withdraw(pool, id, 'zz', BEFORE)).toBe(false);
    expect((await getCampaign(pool, id)).participants).toEqual(['a']);
  });
});
