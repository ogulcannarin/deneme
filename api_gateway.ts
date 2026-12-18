import { UserService } from './user_service';
import { OrderService } from './order_service';

export interface GatewayRequest {
  route: string;
  payload: any;
}

export class ApiGateway {
  constructor(private readonly users: UserService, private readonly orders: OrderService) {}

  handle(request: GatewayRequest): unknown {
    const p: any = request.payload ?? {};
    switch (request.route) {
      case 'users.register':
        return this.users.register(p.email, p.password);
      case 'users.login':
        return this.users.login(p.email, p.password);
      case 'orders.create':
        return this.orders.create(p);
      case 'orders.get':
        return this.orders.get(p.orderId);
      case 'orders.update':
        return this.orders.update(p.orderId, p.fields ?? {});
      case 'orders.cancel':
        return this.orders.cancel(p.orderId);
      case 'orders.resume':
        return this.orders.resume();
      default:
        throw new Error(`unknown route: ${request.route}`);
    }
  }
}
