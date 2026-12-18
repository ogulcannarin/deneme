export interface Order {
  id: number;
  customer: string;
  total: number;
  status: 'new' | 'cancelled';
}

export class InMemoryOrders {
  private nextId: number = 1;
  private readonly orders: Map<number, Order> = new Map<number, Order>();

  add(customer: string, total: number): Order {
    const order: Order = { id: this.nextId, customer: customer, total: total, status: 'new' };
    this.nextId += 1;
    this.orders.set(order.id, order);
    return { ...order };
  }

  get(id: number): Order | undefined {
    const stored = this.orders.get(id);
    if (stored === undefined) {
      return undefined;
    }
    return { ...stored };
  }

  listByCustomer(customer: string): Order[] {
    const result: Order[] = [];
    for (const stored of this.orders.values()) {
      if (stored.customer === customer) {
        result.push({ ...stored });
      }
    }
    return result;
  }

  cancel(id: number): boolean {
    const stored = this.orders.get(id);
    if (stored === undefined || stored.status !== 'new') {
      return false;
    }
    stored.status = 'cancelled';
    return true;
  }
}
