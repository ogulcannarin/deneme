import type { Priority, TodoItem } from './todo_item';

const RANK: Record<Priority, number> = { high: 0, medium: 1, low: 2 };

export class TodoBoard {
  private items: TodoItem[] = [];
  private nextId: number = 1;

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
      throw new RangeError(`no todo item with id ${id}`);
    }
    item.done = true;
  }

  pending(): TodoItem[] {
    // Array.prototype.sort is stable, so equal ranks keep insertion order.
    return this.items
      .filter((i) => !i.done)
      .sort((a, b) => RANK[a.priority] - RANK[b.priority])
      .map((i) => ({ ...i }));
  }

  stats(): { total: number; done: number } {
    const done = this.items.filter((i) => i.done).length;
    return { total: this.items.length, done };
  }
}
