import type { OrderRepository, NewOrder, Order } from './order_repository';
import type { EventPublisher } from './order_event_publisher';

export class OrderService {
  constructor(private readonly repo: OrderRepository, private readonly publisher: EventPublisher) {}

  async createOrder(input: NewOrder): Promise<Order> {
    const order = await this.repo.save(input);
    await this.publisher.publish(order);
    return order;
  }
}
