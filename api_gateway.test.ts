import { describe, it, expect } from 'vitest';
import { UserService } from './user_service';
import { ProductService } from './product_service';
import { InventoryService } from './inventory_service';
import { PaymentService, ServiceUnavailableError, type Outcome } from './payment_service';
import { NotificationService } from './notification_service';
import { AuditService } from './audit_service';
import { MessageQueue, Outbox } from './message_queue';
import { OrderService, OrderStore, type CreateOrderRequest, type Order } from './order_service';
import { ApiGateway } from './api_gateway';

function build(outcome?: Outcome) {
  const users = new UserService();
  const products = new ProductService();
  const inventory = new InventoryService();
  const payment = new PaymentService(outcome);
  const notifications = new NotificationService();
  const audit = new AuditService();
  const queue = new MessageQueue();
  const outbox = new Outbox((topic, messageId, body) => queue.publish(topic, messageId, body));
  const store = new OrderStore();
  const orders = new OrderService({ store, products, inventory, payment, notifications, audit, outbox });
  const apple = products.create('apple', 2);
  inventory.addStock(apple.productId, 10);
  return { users, products, inventory, payment, notifications, audit, queue, outbox, store, orders, apple };
}
type Built = ReturnType<typeof build>;

function req(productId: string, key: string, quantity: number): CreateOrderRequest {
  return { idempotencyKey: key, userId: 'u1', items: [{ productId, quantity }] };
}

function restart(b: Built): OrderService {
  return new OrderService({ store: b.store, products: b.products, inventory: b.inventory, payment: b.payment, notifications: b.notifications, audit: b.audit, outbox: b.outbox });
}

function events(list: { event: string }[]): string[] {
  return list.map((e) => e.event);
}

it('kayıt işlemi kullanıcıya bir userId döndürür', () => {
  const r = new UserService().register('a@x.com', 'pw');
  expect(typeof r.userId).toBe('string');
  expect(r.userId.length).toBeGreaterThan(0);
});

it('aynı e-posta ile ikinci kayıt Error fırlatır', () => {
  const s = new UserService();
  s.register('a@x.com', 'pw');
  expect(() => s.register('a@x.com', 'pw2')).toThrow(Error);
});

it('doğru şifreyle login, kayıtta dönen userId değerini döndürür', () => {
  const s = new UserService();
  const r = s.register('a@x.com', 'pw');
  expect(s.login('a@x.com', 'pw').userId).toBe(r.userId);
});

it('yanlış şifreyle login Error fırlatır', () => {
  const s = new UserService();
  s.register('a@x.com', 'pw');
  expect(() => s.login('a@x.com', 'wrong')).toThrow(Error);
});

it('ürün oluşturulunca productId, name ve price alanları döner', () => {
  const p = new ProductService().create('apple', 2);
  expect(typeof p.productId).toBe('string');
  expect(p.name).toBe('apple');
  expect(p.price).toBe(2);
});

it('negatif fiyatla ürün oluşturulunca RangeError fırlatır', () => {
  expect(() => new ProductService().create('x', -1)).toThrow(RangeError);
});

it('setPrice fiyatı günceller ve list yeni fiyatı gösterir', () => {
  const s = new ProductService();
  const p = s.create('apple', 2);
  s.setPrice(p.productId, 3.5);
  expect(s.list().find((x) => x.productId === p.productId)?.price).toBe(3.5);
});

it('setPrice negatif fiyatla RangeError fırlatır', () => {
  const s = new ProductService();
  const p = s.create('apple', 2);
  expect(() => s.setPrice(p.productId, -1)).toThrow(RangeError);
});

it('bilinmeyen productId ile update Error fırlatır', () => {
  expect(() => new ProductService().update('nope', { name: 'x' })).toThrow(Error);
});

it('update ürün adını günceller', () => {
  const s = new ProductService();
  const p = s.create('apple', 2);
  s.update(p.productId, { name: 'pear' });
  expect(s.get(p.productId).name).toBe('pear');
});

it('list tüm ürünleri dizi olarak döndürür', () => {
  const s = new ProductService();
  s.create('a', 1);
  s.create('b', 2);
  const l = s.list();
  expect(Array.isArray(l)).toBe(true);
  expect(l.length).toBe(2);
});

it('addStock sonrası getStock eklenen miktarı verir', () => {
  const inv = new InventoryService();
  inv.addStock('p1', 4);
  expect(inv.getStock('p1')).toBe(4);
});

it('stoktan fazla rezervasyon Error fırlatır ve stok değişmez', () => {
  const inv = new InventoryService();
  inv.addStock('p1', 3);
  expect(() => inv.reserve('o1', [{ productId: 'p1', quantity: 4 }])).toThrow(Error);
  expect(inv.getStock('p1')).toBe(3);
});

it('rezervasyon tam stok kadar olduğunda kabul edilir ve stok sıfıra düşer', () => {
  const inv = new InventoryService();
  inv.addStock('p1', 5);
  inv.reserve('o1', [{ productId: 'p1', quantity: 5 }]);
  expect(inv.getStock('p1')).toBe(0);
});

it('aynı orderId ile iki kez reserve stoğu yalnız bir kez düşürür', () => {
  const inv = new InventoryService();
  inv.addStock('p1', 10);
  inv.reserve('o1', [{ productId: 'p1', quantity: 3 }]);
  inv.reserve('o1', [{ productId: 'p1', quantity: 3 }]);
  expect(inv.getStock('p1')).toBe(7);
});

it('release rezervasyonu geri verir ve iki kez release stoğu yalnız bir kez artırır', () => {
  const inv = new InventoryService();
  inv.addStock('p1', 10);
  inv.reserve('o1', [{ productId: 'p1', quantity: 3 }]);
  inv.release('o1');
  inv.release('o1');
  expect(inv.getStock('p1')).toBe(10);
});

it('bilinmeyen ürünün getStock çağrısı Error fırlatır', () => {
  expect(() => new InventoryService().getStock('nope')).toThrow(Error);
});

it('ödeme fonksiyonu verilmezse charge success döner', () => {
  expect(new PaymentService().charge('o1', 5).status).toBe('success');
});

it('ödeme fonksiyonu false dönerse charge failed döner', () => {
  expect(new PaymentService(() => false).charge('o1', 5).status).toBe('failed');
});

it('sıfır veya negatif tutarla charge RangeError fırlatır', () => {
  const p = new PaymentService();
  expect(() => p.charge('o1', 0)).toThrow(RangeError);
  expect(() => p.charge('o1', -1)).toThrow(RangeError);
});

it('aynı orderId için charge tekrarlanırsa ikinci bir ödeme oluşmaz', () => {
  let calls = 0;
  const p = new PaymentService(() => {
    calls += 1;
    return true;
  });
  const a = p.charge('o1', 5);
  const b = p.charge('o1', 5);
  expect(b.paymentId).toBe(a.paymentId);
  expect(calls).toBe(1);
});

it('refund status refunded döner ve iade sayısını artırır', () => {
  const p = new PaymentService();
  expect(p.refund('o1', 5).status).toBe('refunded');
  expect(p.refundsFor('o1')).toBe(1);
});

it('başarılı sipariş confirmed olur, toplam fiyatı ve paymentId değerini taşır', () => {
  const b = build();
  const o = b.orders.create(req(b.apple.productId, 'k1', 3));
  expect(o.status).toBe('confirmed');
  expect(o.total).toBe(6);
  expect(typeof o.paymentId).toBe('string');
});

it('aynı idempotencyKey ile tekrar gelen istek ikinci sipariş oluşturmaz ve stoğu tekrar düşürmez', () => {
  const b = build();
  const pid = b.apple.productId;
  const a = b.orders.create(req(pid, 'k1', 3));
  const again = b.orders.create(req(pid, 'k1', 3));
  expect(again.orderId).toBe(a.orderId);
  expect(b.inventory.getStock(pid)).toBe(7);
});

it('aynı idempotencyKey farklı içerikle gelirse orijinal sipariş değişmeden döner, hata fırlatılmaz', () => {
  const b = build();
  const pid = b.apple.productId;
  const a = b.orders.create(req(pid, 'k1', 3));
  const again = b.orders.create(req(pid, 'k1', 5));
  expect(again.orderId).toBe(a.orderId);
  expect(again.items).toEqual([{ productId: pid, quantity: 3 }]);
  expect(b.inventory.getStock(pid)).toBe(7);
});

it('yetersiz stokta create Error fırlatır ve stok değişmez', () => {
  const b = build();
  const pid = b.apple.productId;
  expect(() => b.orders.create(req(pid, 'k1', 11))).toThrow(Error);
  expect(b.inventory.getStock(pid)).toBe(10);
});

it('ödeme başarısızsa sipariş cancelled olarak saklanır ve stok rezervasyonu serbest kalır', () => {
  const b = build(() => false);
  const pid = b.apple.productId;
  const o = b.orders.create(req(pid, 'k2', 2));
  expect(o.status).toBe('cancelled');
  expect(b.orders.get(o.orderId).status).toBe('cancelled');
  expect(b.inventory.getStock(pid)).toBe(10);
});

it('ödeme başarısızsa payment_failed ve order_cancelled bildirimleri ile denetim kayıtları oluşur', () => {
  const b = build(() => false);
  b.orders.create(req(b.apple.productId, 'k2', 2));
  const notes = events(b.notifications.list('u1'));
  expect(notes).toContain('payment_failed');
  expect(notes).toContain('order_cancelled');
  const audits = events(b.audit.list());
  expect(audits).toContain('payment_failed');
  expect(audits).toContain('order_cancelled');
});

it('ödeme servisi 3 denemede de kullanılamazsa sipariş iptal edilir, stok geri gelir ve Error fırlatılır', () => {
  let calls = 0;
  const b = build(() => {
    calls += 1;
    throw new ServiceUnavailableError('down');
  });
  const pid = b.apple.productId;
  expect(() => b.orders.create(req(pid, 'k3', 2))).toThrow(Error);
  expect(calls).toBe(3);
  expect(b.inventory.getStock(pid)).toBe(10);
  expect(events(b.audit.list())).toContain('order_cancelled');
});

it('ödeme servisi iki kez kullanılamaz sonra çalışırsa sipariş onaylanır (üçüncü deneme)', () => {
  let calls = 0;
  const b = build(() => {
    calls += 1;
    if (calls <= 2) throw new ServiceUnavailableError('down');
    return true;
  });
  const o = b.orders.create(req(b.apple.productId, 'k4', 1));
  expect(o.status).toBe('confirmed');
  expect(calls).toBe(3);
});

it('ödeme sırasında servis kapanırsa create hata fırlatır; yeniden başlatılan servis resume ile siparişi tamamlar', () => {
  let calls = 0;
  const b = build(() => {
    calls += 1;
    if (calls === 1) throw new Error('process stopped');
    return true;
  });
  const pid = b.apple.productId;
  expect(() => b.orders.create(req(pid, 'k5', 2))).toThrow(Error);
  const resumed = restart(b).resume();
  expect(resumed.length).toBe(1);
  expect(resumed[0].status).toBe('confirmed');
  expect(b.inventory.getStock(pid)).toBe(8);
  expect(calls).toBe(2);
});

it('confirmed sipariş iptal edilir, ödenmişse iade yapılır ve stok geri gelir', () => {
  const b = build();
  const pid = b.apple.productId;
  const o = b.orders.create(req(pid, 'k6', 3));
  const c = b.orders.cancel(o.orderId);
  expect(c.status).toBe('cancelled');
  expect(b.inventory.getStock(pid)).toBe(10);
  expect(b.payment.refundsFor(o.orderId)).toBe(1);
});

it('cancelled sipariş tekrar iptal edilemez ve Error fırlatır', () => {
  const b = build();
  const o = b.orders.create(req(b.apple.productId, 'k7', 1));
  b.orders.cancel(o.orderId);
  expect(() => b.orders.cancel(o.orderId)).toThrow(Error);
});

it('update note alanını günceller', () => {
  const b = build();
  const o = b.orders.create(req(b.apple.productId, 'k8', 1));
  const u = b.orders.update(o.orderId, { note: 'gift' });
  expect(u.note).toBe('gift');
  expect(b.orders.get(o.orderId).note).toBe('gift');
});

it('update ile items değiştirilemez, Error fırlatılır ve items aynı kalır', () => {
  const b = build();
  const pid = b.apple.productId;
  const o = b.orders.create(req(pid, 'k9', 3));
  expect(() => b.orders.update(o.orderId, { items: [{ productId: pid, quantity: 1 }] })).toThrow(Error);
  expect(b.orders.get(o.orderId).items).toEqual([{ productId: pid, quantity: 3 }]);
});

it('bilinmeyen orderId ile get Error fırlatır', () => {
  const b = build();
  expect(() => b.orders.get('missing')).toThrow(Error);
});

it('iptal işlemi order_cancelled bildirimi ve denetim kaydı oluşturur', () => {
  const b = build();
  const o = b.orders.create(req(b.apple.productId, 'k10', 1));
  b.orders.cancel(o.orderId);
  expect(events(b.notifications.list('u1'))).toContain('order_cancelled');
  expect(events(b.audit.list())).toContain('order_cancelled');
});

it('miktarı 0 olan kalem RangeError fırlatır, miktarı 1 kabul edilir', () => {
  const b = build();
  const pid = b.apple.productId;
  expect(() => b.orders.create(req(pid, 'k11', 0))).toThrow(RangeError);
  expect(b.orders.create(req(pid, 'k12', 1)).status).toBe('confirmed');
});

it('onaylanan sipariş outbox olayını yazar; olay flush ile yayınlanana kadar queue ye gitmez', () => {
  const b = build();
  const got: string[] = [];
  b.queue.subscribe('order.confirmed', (id) => {
    got.push(id);
  });
  b.orders.create(req(b.apple.productId, 'k13', 1));
  expect(got).toEqual([]);
  expect(b.outbox.flush()).toBe(1);
  expect(got.length).toBe(1);
});

it('outbox yayını iki kez başarısız olsa da üçüncü denemede yayınlanır ve flush 1 döner', () => {
  const queue = new MessageQueue();
  let failures = 0;
  const outbox = new Outbox((t, id, body) => {
    if (failures < 2) {
      failures += 1;
      throw new Error('down');
    }
    queue.publish(t, id, body);
  });
  outbox.write('order.confirmed', 'm1', {});
  expect(outbox.flush()).toBe(1);
  expect(failures).toBe(2);
  expect(outbox.pendingCount()).toBe(0);
});

it('outbox üç denemede de başarısız olursa Error fırlatır ve olay bekleyen kalır', () => {
  const outbox = new Outbox(() => {
    throw new Error('down');
  });
  outbox.write('order.confirmed', 'm1', {});
  expect(() => outbox.flush()).toThrow(Error);
  expect(outbox.pendingCount()).toBe(1);
});

it('aynı mesaj tekrar teslim edildiğinde sipariş, stok ve ödeme bir kez işlenir', () => {
  let calls = 0;
  const b = build(() => {
    calls += 1;
    return true;
  });
  const pid = b.apple.productId;
  b.queue.subscribe('order.requested', (_id, body) => {
    b.orders.create(body as CreateOrderRequest);
  });
  b.queue.publish('order.requested', 'msg-1', req(pid, 'key-1', 3));
  b.queue.redeliver('msg-1');
  b.queue.redeliver('msg-1');
  expect(b.inventory.getStock(pid)).toBe(7);
  expect(calls).toBe(1);
  expect(events(b.audit.list()).filter((e) => e === 'order_confirmed').length).toBe(1);
  expect(events(b.notifications.list('u1')).filter((e) => e === 'order_confirmed').length).toBe(1);
});

it('eşzamanlı ardışık iki siparişte stok negatife düşmez ve ikinci sipariş Error alır', () => {
  const b = build();
  const pid = b.apple.productId;
  b.orders.create(req(pid, 'a', 6));
  expect(() => b.orders.create(req(pid, 'b', 6))).toThrow(Error);
  expect(b.inventory.getStock(pid)).toBe(4);
});

it('başarılı siparişte sipariş, stok ve ödeme verileri birbiriyle tutarlıdır', () => {
  const b = build();
  const pid = b.apple.productId;
  const o = b.orders.create(req(pid, 'k14', 3));
  expect(b.inventory.getStock(pid)).toBe(7);
  expect(o.total).toBe(6);
  expect(typeof o.paymentId).toBe('string');
  expect(b.payment.refundsFor(o.orderId)).toBe(0);
  expect(b.orders.get(o.orderId).status).toBe('confirmed');
});

it('queue en az bir kez teslim eder; redeliver handler ı aynı messageId ile tekrar çağırır', () => {
  const queue = new MessageQueue();
  const got: string[] = [];
  queue.subscribe('t', (id) => {
    got.push(id);
  });
  queue.publish('t', 'm1', {});
  queue.redeliver('m1');
  expect(got).toEqual(['m1', 'm1']);
});

it('gateway users.register isteğini kullanıcı servisine yönlendirir ve userId döner', () => {
  const b = build();
  const gw = new ApiGateway(b.users, b.orders);
  const r = gw.handle({ route: 'users.register', payload: { email: 'a@x.com', password: 'pw' } }) as { userId: string };
  expect(typeof r.userId).toBe('string');
});

it('gateway orders.create isteğini sipariş servisine yönlendirir', () => {
  const b = build();
  const gw = new ApiGateway(b.users, b.orders);
  const o = gw.handle({ route: 'orders.create', payload: req(b.apple.productId, 'gk', 1) }) as Order;
  expect(o.status).toBe('confirmed');
});

it('gateway bilinmeyen route için Error fırlatır', () => {
  const b = build();
  const gw = new ApiGateway(b.users, b.orders);
  expect(() => gw.handle({ route: 'no.such.route', payload: {} })).toThrow(Error);
});

it('bildirimler userId ile filtrelenerek listelenir', () => {
  const n = new NotificationService();
  n.notify('u1', 'order_confirmed', 'o1');
  n.notify('u2', 'order_confirmed', 'o2');
  const l = n.list('u1');
  expect(l.length).toBe(1);
  expect(l[0].userId).toBe('u1');
});
