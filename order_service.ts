import { ProductService } from './product_service';
import { InventoryService } from './inventory_service';
import { PaymentService, ChargeResult, ServiceUnavailableError } from './payment_service';
import { NotificationService } from './notification_service';
import { AuditService } from './audit_service';
import { Outbox } from './message_queue';

export type OrderStatus = 'pending' | 'confirmed' | 'cancelled';

export interface OrderItem {
  productId: string;
  quantity: number;
}

export interface CreateOrderRequest {
  idempotencyKey: string;
  userId: string;
  items: OrderItem[];
}

export interface Order {
  orderId: string;
  idempotencyKey: string;
  userId: string;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  paymentId?: string;
  note: string;
}

export interface OrderServiceDeps {
  store: OrderStore;
  products: ProductService;
  inventory: InventoryService;
  payment: PaymentService;
  notifications: NotificationService;
  audit: AuditService;
  outbox: Outbox;
}

export class OrderStore {
  readonly keys: Map<string, string> = new Map<string, string>();
  readonly orders: Map<string, Order> = new Map<string, Order>();
  seq = 0;
}

const MAX_PAYMENT_ATTEMPTS = 3;

type Step = 'stored' | 'reserved';

// Recorded workflow steps, kept per store so that a restarted service
// sharing the same store can resume half-finished orders.
const stepsByStore = new WeakMap<OrderStore, Map<string, Step>>();

function copyOrder(order: Order): Order {
  return { ...order, items: order.items.map((i) => ({ productId: i.productId, quantity: i.quantity })) };
}

function validateItems(items: OrderItem[]): void {
  if (items.length === 0) {
    throw new RangeError('order must contain at least one item');
  }
  for (const item of items) {
    if (!Number.isInteger(item.quantity) || item.quantity < 1) {
      throw new RangeError(`invalid quantity: ${String(item.quantity)}`);
    }
  }
}

function sameItems(a: OrderItem[], b: OrderItem[]): boolean {
  if (a.length !== b.length) {
    return false;
  }
  return a.every((x, i) => {
    const y = b[i];
    return y !== undefined && x.productId === y.productId && x.quantity === y.quantity;
  });
}

export class OrderService {
  constructor(private readonly deps: OrderServiceDeps) {}

  create(req: CreateOrderRequest): Order {
    const { store, products, inventory, audit } = this.deps;
    const existingId = store.keys.get(req.idempotencyKey);
    if (existingId !== undefined) {
      return copyOrder(this.mustGet(existingId));
    }
    validateItems(req.items);
    const items: OrderItem[] = req.items.map((i) => ({ productId: i.productId, quantity: i.quantity }));
    let total = 0;
    for (const item of items) {
      total += products.get(item.productId).price * item.quantity;
    }
    store.seq += 1;
    const orderId = `ord-${store.seq}`;
    const order: Order = {
      orderId,
      idempotencyKey: req.idempotencyKey,
      userId: req.userId,
      items,
      total,
      status: 'pending',
      note: '',
    };
    store.orders.set(orderId, order);
    store.keys.set(req.idempotencyKey, orderId);
    this.steps().set(orderId, 'stored');
    try {
      inventory.reserve(orderId, items);
    } catch (err) {
      store.orders.delete(orderId);
      store.keys.delete(req.idempotencyKey);
      this.steps().delete(orderId);
      throw err;
    }
    this.steps().set(orderId, 'reserved');
    audit.record('order_created', { orderId, userId: req.userId, total });

    const outcome = this.attemptPayment(order);
    if (outcome === 'unavailable') {
      this.cancelInternal(order, 'payment_unavailable', false);
      throw new ServiceUnavailableError('payment service unavailable after all attempts');
    }
    this.finalizePayment(order, outcome);
    return copyOrder(order);
  }

  get(orderId: string): Order {
    return copyOrder(this.mustGet(orderId));
  }

  update(orderId: string, fields: { note?: string; items?: OrderItem[] }): Order {
    const order = this.mustGet(orderId);
    if (fields.items !== undefined && !sameItems(fields.items, order.items)) {
      throw new Error('order items cannot be changed');
    }
    if (fields.note !== undefined) {
      order.note = fields.note;
    }
    return copyOrder(order);
  }

  cancel(orderId: string): Order {
    const order = this.mustGet(orderId);
    if (order.status === 'cancelled') {
      throw new Error(`order already cancelled: ${orderId}`);
    }
    let refunded = false;
    if (order.status === 'confirmed') {
      this.deps.payment.refund(orderId, order.total);
      refunded = true;
    }
    this.cancelInternal(order, 'cancelled_by_request', refunded);
    return copyOrder(order);
  }

  resume(): Order[] {
    const { store, inventory } = this.deps;
    const resumed: Order[] = [];
    for (const order of Array.from(store.orders.values())) {
      if (order.status !== 'pending') {
        continue;
      }
      if (this.steps().get(order.orderId) === 'stored') {
        try {
          inventory.reserve(order.orderId, order.items);
        } catch {
          this.cancelInternal(order, 'reservation_failed', false);
          resumed.push(copyOrder(order));
          continue;
        }
        this.steps().set(order.orderId, 'reserved');
      }
      const outcome = this.attemptPayment(order);
      if (outcome === 'unavailable') {
        continue;
      }
      this.finalizePayment(order, outcome);
      resumed.push(copyOrder(order));
    }
    return resumed;
  }

  private attemptPayment(order: Order): ChargeResult | 'unavailable' {
    for (let attempt = 1; attempt <= MAX_PAYMENT_ATTEMPTS; attempt += 1) {
      try {
        return this.deps.payment.charge(order.orderId, order.total);
      } catch (err) {
        if (!(err instanceof ServiceUnavailableError)) {
          throw err;
        }
      }
    }
    return 'unavailable';
  }

  private finalizePayment(order: Order, result: ChargeResult): void {
    const { outbox, notifications, audit } = this.deps;
    if (result.status === 'success') {
      order.status = 'confirmed';
      order.paymentId = result.paymentId;
      outbox.write('order.confirmed', `order-confirmed:${order.orderId}`, {
        orderId: order.orderId,
        total: order.total,
        paymentId: result.paymentId,
      });
      notifications.notify(order.userId, 'order_confirmed', order.orderId);
      audit.record('order_confirmed', { orderId: order.orderId, paymentId: result.paymentId, total: order.total });
      return;
    }
    notifications.notify(order.userId, 'payment_failed', order.orderId);
    audit.record('payment_failed', { orderId: order.orderId });
    this.cancelInternal(order, 'payment_failed', false);
  }

  private cancelInternal(order: Order, reason: string, refunded: boolean): void {
    const { inventory, notifications, audit } = this.deps;
    inventory.release(order.orderId);
    order.status = 'cancelled';
    notifications.notify(order.userId, 'order_cancelled', order.orderId);
    audit.record('order_cancelled', { orderId: order.orderId, reason, refunded });
  }

  private steps(): Map<string, Step> {
    let map = stepsByStore.get(this.deps.store);
    if (map === undefined) {
      map = new Map<string, Step>();
      stepsByStore.set(this.deps.store, map);
    }
    return map;
  }

  private mustGet(orderId: string): Order {
    const order = this.deps.store.orders.get(orderId);
    if (order === undefined) {
      throw new Error(`unknown order: ${orderId}`);
    }
    return order;
  }
}
