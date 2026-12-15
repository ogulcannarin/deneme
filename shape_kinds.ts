export interface Shape {
  area(): number;
  perimeter(): number;
  name: string;
}

function checkName(name: string): void {
  if (name === "") {
    throw new RangeError("name must not be empty");
  }
}

function checkSize(value: number, label: string): void {
  if (!(value > 0)) {
    throw new RangeError(`${label} must be greater than 0`);
  }
}

export class Circle implements Shape {
  public name: string;
  public readonly radius: number;

  constructor(name: string, radius: number) {
    checkName(name);
    checkSize(radius, "radius");
    this.name = name;
    this.radius = radius;
  }

  area(): number {
    return Math.PI * this.radius * this.radius;
  }

  perimeter(): number {
    return 2 * Math.PI * this.radius;
  }
}

export class Rect implements Shape {
  public name: string;
  public readonly width: number;
  public readonly height: number;

  constructor(name: string, width: number, height: number) {
    checkName(name);
    checkSize(width, "width");
    checkSize(height, "height");
    this.name = name;
    this.width = width;
    this.height = height;
  }

  area(): number {
    return this.width * this.height;
  }

  perimeter(): number {
    return 2 * (this.width + this.height);
  }
}
