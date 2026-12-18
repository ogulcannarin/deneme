import { describe, it, expect } from 'vitest';
import { InMemoryOrders } from './r8_memory_orders';
import type { Order } from './r8_memory_orders';

describe('InMemoryOrders', () => {
  it('add ilk siparişe id 1 verir, müşteri ve toplamı saklar ve durumu new yapar', () => {
    const repo = new InMemoryOrders();
    const o: Order = repo.add('ayse', 250);
    expect(o.id).toBe(1);
    expect(o.customer).toBe('ayse');
    expect(o.total).toBe(250);
    expect(o.status).toBe('new');
  });

  it('add her yeni siparişte id değerini bir artırır: 1, 2, 3', () => {
    const repo = new InMemoryOrders();
    const a = repo.add('ali', 10);
    const b = repo.add('veli', 20);
    const c = repo.add('ali', 30);
    expect([a.id, b.id, c.id]).toEqual([1, 2, 3]);
  });

  it('get verilen id nin siparişini müşteri, toplam ve durum bilgisiyle döner', () => {
    const repo = new InMemoryOrders();
    repo.add('ali', 10);
    repo.add('veli', 20);
    const o = repo.get(2);
    expect(o).toBeDefined();
    expect(o?.id).toBe(2);
    expect(o?.customer).toBe('veli');
    expect(o?.total).toBe(20);
    expect(o?.status).toBe('new');
  });

  it('get bilinmeyen id için undefined döner (id 0 ve var olmayan id)', () => {
    const repo = new InMemoryOrders();
    repo.add('ali', 10);
    expect(repo.get(0)).toBeUndefined();
    expect(repo.get(42)).toBeUndefined();
  });

  it('listByCustomer bir müşterinin siparişlerini ekleme sırasıyla döner', () => {
    const repo = new InMemoryOrders();
    repo.add('ali', 1);
    repo.add('ali', 2);
    repo.add('ali', 3);
    const ids = repo.listByCustomer('ali').map((o) => o.id);
    expect(ids).toEqual([1, 2, 3]);
  });

  it('listByCustomer siparişi olmayan müşteri için boş dizi döner', () => {
    const repo = new InMemoryOrders();
    repo.add('ali', 1);
    const list = repo.listByCustomer('hiç_yok');
    expect(Array.isArray(list)).toBe(true);
    expect(list.length).toBe(0);
  });

  it('listByCustomer yalnız istenen müşterinin siparişlerini içerir', () => {
    const repo = new InMemoryOrders();
    repo.add('ali', 1);
    repo.add('veli', 2);
    repo.add('ali', 3);
    const list = repo.listByCustomer('ali');
    expect(list.map((o) => o.customer)).toEqual(['ali', 'ali']);
    expect(list.map((o) => o.total)).toEqual([1, 3]);
  });

  it('cancel yeni siparişi iptal eder, true döner ve get durumu cancelled gösterir', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('ali', 10);
    expect(repo.cancel(o.id)).toBe(true);
    expect(repo.get(o.id)?.status).toBe('cancelled');
  });

  it('cancel bilinmeyen id için false döner ve diğer siparişleri değiştirmez', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('ali', 10);
    expect(repo.cancel(99)).toBe(false);
    expect(repo.cancel(0)).toBe(false);
    expect(repo.get(o.id)?.status).toBe('new');
  });

  it('cancel zaten iptal edilmiş siparişte false döner ve durum cancelled kalır', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('ali', 10);
    expect(repo.cancel(o.id)).toBe(true);
    expect(repo.cancel(o.id)).toBe(false);
    expect(repo.get(o.id)?.status).toBe('cancelled');
  });

  it('add ile dönen siparişi değiştirmek depodaki siparişi değiştirmez', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('ali', 10);
    o.status = 'cancelled';
    o.total = 999;
    o.customer = 'baska';
    const stored = repo.get(o.id);
    expect(stored?.status).toBe('new');
    expect(stored?.total).toBe(10);
    expect(stored?.customer).toBe('ali');
  });

  it('get ile dönen siparişi değiştirmek depodaki siparişi değiştirmez', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('ali', 10);
    const copy = repo.get(o.id);
    expect(copy).toBeDefined();
    if (copy) {
      copy.status = 'cancelled';
      copy.total = 0;
    }
    const stored = repo.get(o.id);
    expect(stored?.status).toBe('new');
    expect(stored?.total).toBe(10);
  });

  it('listByCustomer ile dönen siparişleri değiştirmek depodaki siparişleri değiştirmez', () => {
    const repo = new InMemoryOrders();
    repo.add('ali', 10);
    const list = repo.listByCustomer('ali');
    list[0].status = 'cancelled';
    list[0].total = 0;
    const again = repo.listByCustomer('ali');
    expect(again[0].status).toBe('new');
    expect(again[0].total).toBe(10);
  });
});
