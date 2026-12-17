import type { Shape } from "./figure_kinds";

export class ShapeRegistry {
  private shapes: Shape[] = [];

  add(shape: Shape): void {
    if (this.shapes.some((s) => s.name === shape.name)) {
      throw new RangeError(`duplicate shape name: ${shape.name}`);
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
    for (const s of this.shapes) {
      if (best === undefined || s.area() > best.area()) {
        best = s;
      }
    }
    return best;
  }

  remove(name: string): boolean {
    const index = this.shapes.findIndex((s) => s.name === name);
    if (index === -1) {
      return false;
    }
    this.shapes.splice(index, 1);
    return true;
  }

  byPerimeter(): string[] {
    const sorted = this.shapes.slice().sort((a, b) => {
      const pa = a.perimeter();
      const pb = b.perimeter();
      if (pa < pb) {
        return -1;
      }
      if (pa > pb) {
        return 1;
      }
      return 0;
    });
    return sorted.map((s) => s.name);
  }
}
