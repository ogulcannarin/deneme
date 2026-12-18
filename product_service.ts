export interface Product {
  productId: string;
  name: string;
  price: number;
}

function assertPrice(price: number): void {
  if (typeof price !== 'number' || !Number.isFinite(price) || price < 0) {
    throw new RangeError(`invalid price: ${String(price)}`);
  }
}

export class ProductService {
  private readonly products = new Map<string, Product>();
  private seq = 0;

  create(name: string, price: number): Product {
    assertPrice(price);
    this.seq += 1;
    const product: Product = { productId: `prod-${this.seq}`, name, price };
    this.products.set(product.productId, product);
    return { ...product };
  }

  get(productId: string): Product {
    return { ...this.find(productId) };
  }

  list(): Product[] {
    return Array.from(this.products.values()).map((p) => ({ ...p }));
  }

  setPrice(productId: string, price: number): Product {
    assertPrice(price);
    const product = this.find(productId);
    product.price = price;
    return { ...product };
  }

  update(productId: string, fields: { name?: string }): Product {
    const product = this.find(productId);
    if (fields.name !== undefined) {
      product.name = fields.name;
    }
    return { ...product };
  }

  private find(productId: string): Product {
    const product = this.products.get(productId);
    if (product === undefined) {
      throw new Error(`unknown product: ${productId}`);
    }
    return product;
  }
}
