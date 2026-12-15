import type { Priority, TodoItem } from './todo_item';

const PRIORITY_RANK: Record<Priority, number> = {
  high: 0,
  medium: 1,
  low: 2,
};

export class TodoBoard {
  private items: TodoItem[] = [];
  private nextId = 1;

  add(title: string, priority: Priority): TodoItem {
    const trimmed = title.trim();
    if (trimmed.length === 0) {
      throw new RangeError('title must not be blank');
    }
    const item: TodoItem = {
      id: this.nextId,
      title: trimmed,
      priority,
      done: false,
    };
    this.nextId += 1;
    this.items.push(item);
    return { ...item };
  }

  complete(id: number): void {
    const item = this.items.find((i) => i.id === id);
    if (item === undefined) {
      throw new RangeError(`no todo with id ${id}`);
    }
    item.done = true;
  }

  pending(): TodoItem[] {
    // Array.prototype.sort is stable, and items are stored in insertion order,
    // so ties within a priority keep their insertion order.
    return this.items
      .filter((i) => !i.done)
      .map((i) => ({ ...i }))
      .sort((a, b) => PRIORITY_RANK[a.priority] - PRIORITY_RANK[b.priority]);
  }

  stats(): { total: number; done: number } {
    let done = 0;
    for (const item of this.items) {
      if (item.done) {
        done += 1;
      }
    }
    return { total: this.items.length, done };
  }
}
