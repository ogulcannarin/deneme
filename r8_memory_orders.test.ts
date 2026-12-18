import { describe, it, expect } from 'vitest';
import { InMemoryOrders, Order } from './r8_memory_orders';

describe('bellek içi sipariş deposu', () => {
  it('id\'ler 1\'den başlar ve her yeni siparişte bir artar', () => {
    const repo = new InMemoryOrders();
    const a = repo.add('Ali', 10);
    const b = repo.add('Veli', 20);
    const c = repo.add('Ali', 30);
    expect([a.id, b.id, c.id]).toEqual([1, 2, 3]);
  });

  it('yeni bir depo id\'leri yeniden 1\'den başlatır', () => {
    const first = new InMemoryOrders();
    first.add('Ali', 10);
    first.add('Ali', 11);
    const second = new InMemoryOrders();
    expect(second.add('Ali', 5).id).toBe(1);
  });

  it('yeni eklenen sipariş durumu \'new\' olarak döner', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('Ali', 10);
    expect(o.status).toBe('new');
    expect(repo.get(o.id)?.status).toBe('new');
  });

  it('add dönen siparişte müşteri ve toplam verilen değerlerdir', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('Ayşe', 42.5);
    expect(o.customer).toBe('Ayşe');
    expect(o.total).toBe(42.5);
  });

  it('get eklenen siparişi id ile döner', () => {
    const repo = new InMemoryOrders();
    const a = repo.add('Ali', 10);
    const b = repo.add('Veli', 20);
    const got = repo.get(b.id);
    expect(got).toEqual({ id: 2, customer: 'Veli', total: 20, status: 'new' });
    expect(repo.get(a.id)?.customer).toBe('Ali');
  });

  it('get bilinmeyen id için undefined döner', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('Ali', 10);
    expect(repo.get(999)).toBeUndefined();
    expect(repo.get(o.id)?.total).toBe(10);
  });

  it('listByCustomer o müşterinin siparişlerini ekleme sırasıyla döner', () => {
    const repo = new InMemoryOrders();
    repo.add('Ali', 10);
    repo.add('Veli', 5);
    repo.add('Ali', 20);
    repo.add('Ali', 30);
    const list: Order[] = repo.listByCustomer('Ali');
    expect(list.map((o) => o.id)).toEqual([1, 3, 4]);
    expect(list.map((o) => o.total)).toEqual([10, 20, 30]);
  });

  it('listByCustomer siparişi olmayan müşteri için boş dizi döner', () => {
    const repo = new InMemoryOrders();
    repo.add('Veli', 5);
    expect(repo.listByCustomer('Ali')).toEqual([]);
    expect(repo.listByCustomer('Veli')).toHaveLength(1);
  });

  it('müşteri adı tam eşleşmeyle karşılaştırılır: \'Ali\' ve \'ali\' farklı müşterilerdir', () => {
    const repo = new InMemoryOrders();
    repo.add('Ali', 10);
    repo.add('ali', 20);
    expect(repo.listByCustomer('Ali').map((o) => o.total)).toEqual([10]);
    expect(repo.listByCustomer('ali').map((o) => o.total)).toEqual([20]);
  });

  it('cancel \'new\' durumundaki siparişi \'cancelled\' yapar ve true döner', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('Ali', 10);
    expect(repo.cancel(o.id)).toBe(true);
    expect(repo.get(o.id)?.status).toBe('cancelled');
  });

  it('cancel yalnız verilen siparişi iptal eder, diğer siparişler \'new\' kalır', () => {
    const repo = new InMemoryOrders();
    const first = repo.add('Ali', 10);
    const second = repo.add('Ali', 20);
    expect(repo.cancel(first.id)).toBe(true);
    expect(repo.get(first.id)?.status).toBe('cancelled');
    expect(repo.get(second.id)?.status).toBe('new');
  });

  it('cancel bilinmeyen id için false döner ve mevcut siparişi değiştirmez', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('Ali', 10);
    expect(repo.cancel(999)).toBe(false);
    expect(repo.get(o.id)?.status).toBe('new');
  });

  it('cancel zaten iptal edilmiş siparişte false döner ve sipariş iptal kalır', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('Ali', 10);
    expect(repo.cancel(o.id)).toBe(true);
    expect(repo.cancel(o.id)).toBe(false);
    expect(repo.get(o.id)?.status).toBe('cancelled');
  });

  it('get\'ten dönen sipariş kopyadır: değiştirmek depodaki siparişi etkilemez', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('Ali', 10);
    const copy = repo.get(o.id) as Order;
    copy.total = 999;
    copy.status = 'cancelled';
    expect(repo.get(o.id)).toEqual({ id: o.id, customer: 'Ali', total: 10, status: 'new' });
  });

  it('listByCustomer\'dan dönen siparişler kopyadır: değiştirmek depodaki siparişi etkilemez', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('Ali', 10);
    const list = repo.listByCustomer('Ali');
    list[0].total = 999;
    list[0].status = 'cancelled';
    expect(repo.get(o.id)).toEqual({ id: o.id, customer: 'Ali', total: 10, status: 'new' });
  });

  it('add\'den dönen sipariş de kopyadır: değiştirmek depodaki siparişi etkilemez', () => {
    const repo = new InMemoryOrders();
    const o = repo.add('Ali', 10);
    o.total = 999;
    o.status = 'cancelled';
    expect(repo.get(o.id)).toEqual({ id: 1, customer: 'Ali', total: 10, status: 'new' });
    expect(repo.listByCustomer('Ali')).toEqual([{ id: 1, customer: 'Ali', total: 10, status: 'new' }]);
  });
});
