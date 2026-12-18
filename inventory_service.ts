export interface ReservedItem {
  productId: string;
  quantity: number;
}

export class InventoryService {
  private readonly stock = new Map<string, number>();
  private readonly reservations = new Map<string, ReservedItem[]>();

  addStock(productId: string, quantity: number): void {
    if (!Number.isInteger(quantity) || quantity < 0) {
      throw new RangeError(`invalid quantity: ${String(quantity)}`);
    }
    this.stock.set(productId, (this.stock.get(productId) ?? 0) + quantity);
  }

  getStock(productId: string): number {
    const quantity = this.stock.get(productId);
    if (quantity === undefined) {
      throw new Error(`unknown product: ${productId}`);
    }
    return quantity;
  }

  reserve(orderId: string, items: ReservedItem[]): void {
    if (this.reservations.has(orderId)) {
      return;
    }
    const need = new Map<string, number>();
    for (const item of items) {
      if (!Number.isInteger(item.quantity) || item.quantity < 1) {
        throw new RangeError(`invalid quantity: ${String(item.quantity)}`);
      }
      need.set(item.productId, (need.get(item.productId) ?? 0) + item.quantity);
    }
    const after = new Map<string, number>();
    for (const [productId, quantity] of need) {
      const have = this.stock.get(productId);
      if (have === undefined) {
        throw new Error(`unknown product: ${productId}`);
      }
      if (have < quantity) {
        throw new Error(`insufficient stock for ${productId}`);
      }
      after.set(productId, have - quantity);
    }
    for (const [productId, left] of after) {
      this.stock.set(productId, left);
    }
    this.reservations.set(orderId, items.map((i) => ({ productId: i.productId, quantity: i.quantity })));
  }

  release(orderId: string): void {
    const items = this.reservations.get(orderId);
    if (items === undefined) {
      return;
    }
    for (const item of items) {
      this.stock.set(item.productId, (this.stock.get(item.productId) ?? 0) + item.quantity);
    }
    this.reservations.delete(orderId);
  }
}
