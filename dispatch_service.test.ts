import { describe, it, expect } from 'vitest';
import { DispatchService } from './dispatch_service';
import { DATABASE_URL } from './sandbox_services';

async function withService(schema: string, body: (svc: DispatchService) => Promise<void>): Promise<void> {
  const svc = new DispatchService(DATABASE_URL, schema);
  try {
    await body(svc);
  } finally {
    await svc.close();
  }
}

describe('en yakın sürücü eşleştirme', () => {
  it('Çağrı, koordinatlara göre en yakın boş sürücüye (A) teklif edilir; daha uzaktaki B seçilmez', () => withService('t_nearest_basic', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
  }));

  it('Sürücüler farklı sırayla eklense de en yakın boş sürücü seçilir', () => withService('t_nearest_order', async (svc) => {
    await svc.addDriver('C', 41.2, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    await svc.addDriver('A', 41.0, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
  }));

  it('Mesafe büyük daire (haversine) ile ölçülür: (60,0) çağrısında (60,0.6) sürücüsü (60.4,0) sürücüsünden önce seçilir', () => withService('t_haversine', async (svc) => {
    await svc.addDriver('Y', 60.4, 0.0);
    await svc.addDriver('X', 60.0, 0.6);
    expect(await svc.requestCall('c1', 60.0, 0.0, 30000, 0)).toBe('X');
  }));

  it('Boş sürücü yoksa requestCall hata vermeden null döner', () => withService('t_no_driver', async (svc) => {
    await expect(svc.requestCall('c1', 41.01, 29.0, 30000, 0)).resolves.toBeNull();
  }));
});

describe('eşzamanlı çağrılar', () => {
  it('Aynı anda gelen iki çağrıya tek boş sürücü verilmez: sonuçlardan biri sürücü, diğeri null olur', () => withService('t_concurrent_one', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    const results = await Promise.all([
      svc.requestCall('c1', 41.01, 29.0, 30000, 0),
      svc.requestCall('c2', 41.01, 29.0, 30000, 0),
    ]);
    expect(results.filter((r) => r === 'A')).toHaveLength(1);
    expect(results.filter((r) => r === null)).toHaveLength(1);
  }));

  it('Aynı anda gelen iki çağrı iki farklı sürücüye verilir', () => withService('t_concurrent_two', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    const results = await Promise.all([
      svc.requestCall('c1', 41.01, 29.0, 30000, 0),
      svc.requestCall('c2', 41.01, 29.0, 30000, 0),
    ]);
    expect([...results].sort()).toEqual(['A', 'B']);
  }));

  it('Bir sürücüye teklif edilmiş çağrı açıkken aynı sürücü başka bir çağrıya teklif edilmez', () => withService('t_offered_busy', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    await expect(svc.requestCall('c2', 41.01, 29.0, 30000, 0)).resolves.toBeNull();
  }));
});

describe('red', () => {
  it('Teklif reddedilince çağrı sıradaki en yakın boş sürücüye (B) geçer', () => withService('t_decline_next', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.declineCall('c1', 'A', 0)).toBe('B');
  }));

  it('Teklif reddedilince sıradaki boş sürücü yoksa declineCall null döner', () => withService('t_decline_none', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    await expect(svc.declineCall('c1', 'A', 0)).resolves.toBeNull();
  }));

  it('Reddeden sürücü aynı çağrı için bir daha teklif edilmez; sıradaki sürücü de reddedince null döner', () => withService('t_decline_skip', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.declineCall('c1', 'A', 0)).toBe('B');
    await expect(svc.declineCall('c1', 'B', 0)).resolves.toBeNull();
  }));

  it('Reddeden sürücü boşta kalır ve başka bir çağrıya teklif edilebilir', () => withService('t_decline_free', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.declineCall('c1', 'A', 0)).toBe('B');
    expect(await svc.requestCall('c2', 41.0, 29.0, 30000, 0)).toBe('A');
  }));

  it('Red sonrası sıradaki sürücü, ilk sıralamadaki değil, o an boş olan en yakın sürücüdür', () => withService('t_decline_current', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    await svc.addDriver('C', 41.2, 29.0);
    expect(await svc.requestCall('x', 41.051, 29.0, 30000, 0)).toBe('B');
    expect(await svc.acceptCall('x', 'B', 0)).toBe(true);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.declineCall('c1', 'A', 0)).toBe('C');
  }));
});

describe('zaman sınırı', () => {
  it('acceptTimeoutMs dolmadan (29999 ms) teklif ilk sürücüde kalır', () => withService('t_before_limit', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.getOffer('c1', 29999)).toBe('A');
  }));

  it('Süre tam acceptTimeoutMs olduğunda (30000 ms) kabul edilmeyen teklif sıradaki sürücüye (B) geçer', () => withService('t_at_limit', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.getOffer('c1', 30000)).toBe('B');
  }));

  it('Her çağrı kendi acceptTimeoutMs değeriyle çalışır: 1000 ms lik çağrı 2000 ms de geçer, 50000 ms lik çağrı yerinde kalır', () => withService('t_per_call', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    await svc.addDriver('C', 41.2, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 1000, 0)).toBe('A');
    expect(await svc.requestCall('c2', 41.2, 29.0, 50000, 0)).toBe('C');
    expect(await svc.getOffer('c1', 2000)).toBe('B');
    expect(await svc.getOffer('c2', 2000)).toBe('C');
  }));

  it('Süresi dolan sürücü aynı çağrı için atlanır; sıradaki de süresi dolunca getOffer null döner', () => withService('t_timeout_skip', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.getOffer('c1', 30000)).toBe('B');
    await expect(svc.getOffer('c1', 60000)).resolves.toBeNull();
  }));

  it('Süresi dolan sürücü boşta kalır ve başka bir çağrıya teklif edilebilir', () => withService('t_timeout_free', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.getOffer('c1', 30000)).toBe('B');
    expect(await svc.requestCall('c2', 41.0, 29.0, 30000, 30000)).toBe('A');
  }));
});

describe('geç kabul', () => {
  it('Süre dolduktan sonra gelen kabul reddedilir (false), sürücü boşta kalır ve çağrı sıradaki sürücüde (B) kalır', () => withService('t_late_accept', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c7', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.getOffer('c7', 31000)).toBe('B');
    expect(await svc.acceptCall('c7', 'A', 32000)).toBe(false);
    expect(await svc.getOffer('c7', 32000)).toBe('B');
    expect(await svc.requestCall('c8', 41.0, 29.0, 30000, 32000)).toBe('A');
  }));

  it('Süre tam acceptTimeoutMs olduğunda gelen kabul reddedilir (false) ve çağrı sıradaki sürücüye (B) geçer', () => withService('t_accept_at_limit', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.acceptCall('c1', 'A', 30000)).toBe(false);
    expect(await svc.getOffer('c1', 30000)).toBe('B');
  }));

  it('Süre dolmadan (29999 ms) gelen kabul kabul edilir (true)', () => withService('t_accept_before_limit', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.acceptCall('c1', 'A', 29999)).toBe(true);
  }));

  it('Teklif edilmemiş bir sürücünün kabulü reddedilir (false) ve çağrının teklifi değişmez', () => withService('t_accept_not_offered', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    await svc.addDriver('B', 41.05, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.acceptCall('c1', 'B', 0)).toBe(false);
    expect(await svc.getOffer('c1', 0)).toBe('A');
  }));
});

describe('meşgul sürücü', () => {
  it('Kabul eden sürücü meşgul olur: başka bir çağrıda tek uygun sürücü ise null döner', () => withService('t_busy_after_accept', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.acceptCall('c1', 'A', 0)).toBe(true);
    await expect(svc.requestCall('c2', 41.01, 29.0, 30000, 1000)).resolves.toBeNull();
  }));

  it('Meşgul sürücü zaman geçse de kendiliğinden boşalmaz', () => withService('t_busy_stays', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.acceptCall('c1', 'A', 0)).toBe(true);
    await expect(svc.requestCall('c2', 41.01, 29.0, 30000, 10000000)).resolves.toBeNull();
  }));

  it('setDriverFree sonrası sürücü tekrar boş olur ve yeni çağrıya teklif edilebilir', () => withService('t_set_free', async (svc) => {
    await svc.addDriver('A', 41.0, 29.0);
    expect(await svc.requestCall('c1', 41.01, 29.0, 30000, 0)).toBe('A');
    expect(await svc.acceptCall('c1', 'A', 0)).toBe(true);
    await svc.setDriverFree('A');
    expect(await svc.requestCall('c2', 41.01, 29.0, 30000, 1000)).toBe('A');
  }));
});
