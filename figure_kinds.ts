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

function checkPositive(label: string, value: number): void {
  if (!(value > 0)) {
    throw new RangeError(`${label} must be a positive number`);
  }
}

export class Circle implements Shape {
  name: string;
  radius: number;

  constructor(name: string, radius: number) {
    checkName(name);
    checkPositive("radius", radius);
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
  name: string;
  width: number;
  height: number;

  constructor(name: string, width: number, height: number) {
    checkName(name);
    checkPositive("width", width);
    checkPositive("height", height);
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

export class Square implements Shape {
  name: string;
  side: number;

  constructor(name: string, side: number) {
    checkName(name);
    checkPositive("side", side);
    this.name = name;
    this.side = side;
  }

  area(): number {
    return this.side * this.side;
  }

  perimeter(): number {
    return 4 * this.side;
  }
}
