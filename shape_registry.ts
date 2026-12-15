import type { Shape } from "./shape_kinds";

export class ShapeRegistry {
  private readonly shapes: Shape[] = [];

  add(shape: Shape): void {
    if (this.shapes.some((s) => s.name === shape.name)) {
      throw new RangeError(`shape named "${shape.name}" already exists`);
    }
    this.shapes.push(shape);
  }

  totalArea(): number {
    let total = 0;
    for (const s of this.shapes) {
      total += s.area();
    }
    return total;
  }

  largest(): Shape | undefined {
    let best: Shape | undefined = undefined;
    let bestArea = -Infinity;
    for (const s of this.shapes) {
      const a = s.area();
      if (best === undefined || a > bestArea) {
        best = s;
        bestArea = a;
      }
    }
    return best;
  }

  remove(name: string): boolean {
    const index = this.shapes.findIndex((s) => s.name === name);
    if (index < 0) {
      return false;
    }
    this.shapes.splice(index, 1);
    return true;
  }
}
