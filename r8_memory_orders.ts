export interface Order {
  id: number;
  customer: string;
  total: number;
  status: 'new' | 'cancelled';
}

export class InMemoryOrders {
  private readonly orders: Map<number, Order> = new Map<number, Order>();
  private nextId: number = 1;

  add(customer: string, total: number): Order {
    const order: Order = { id: this.nextId, customer, total, status: 'new' };
    this.orders.set(order.id, order);
    this.nextId += 1;
    return { ...order };
  }

  get(id: number): Order | undefined {
    const order = this.orders.get(id);
    if (order === undefined) {
      return undefined;
    }
    return { ...order };
  }

  listByCustomer(customer: string): Order[] {
    const result: Order[] = [];
    for (const order of this.orders.values()) {
      if (order.customer === customer) {
        result.push({ ...order });
      }
    }
    return result;
  }

  cancel(id: number): boolean {
    const order = this.orders.get(id);
    if (order === undefined || order.status !== 'new') {
      return false;
    }
    order.status = 'cancelled';
    return true;
  }
}
