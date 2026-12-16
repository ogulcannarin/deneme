type Priority = 'low' | 'medium' | 'high';

interface TodoItem {
  id: number;
  title: string;
  priority: Priority;
  done: boolean;
}

const PRIORITY_ORDER: readonly Priority[] = ['high', 'medium', 'low'];

function copyItem(item: TodoItem): TodoItem {
  return { id: item.id, title: item.title, priority: item.priority, done: item.done };
}

export class TodoBoard {
  private items: TodoItem[] = [];
  private nextId = 1;

  add(title: string, priority: Priority): TodoItem {
    if (title.trim().length === 0) {
      throw new RangeError('title must not be blank');
    }
    const item: TodoItem = { id: this.nextId, title, priority, done: false };
    this.nextId += 1;
    this.items.push(item);
    return copyItem(item);
  }

  complete(id: number): void {
    const item = this.items.find((candidate) => candidate.id === id);
    if (item === undefined) {
      throw new RangeError(`no todo item with id ${id}`);
    }
    if (item.done) {
      return;
    }
    item.done = true;
  }

  remove(id: number): void {
    const index = this.items.findIndex((candidate) => candidate.id === id);
    if (index === -1) {
      throw new RangeError(`no todo item with id ${id}`);
    }
    this.items.splice(index, 1);
  }

  pending(): TodoItem[] {
    const result: TodoItem[] = [];
    for (const priority of PRIORITY_ORDER) {
      for (const item of this.items) {
        if (!item.done && item.priority === priority) {
          result.push(copyItem(item));
        }
      }
    }
    return result;
  }

  stats(): { total: number; done: number; pending: number } {
    let done = 0;
    for (const item of this.items) {
      if (item.done) {
        done += 1;
      }
    }
    return { total: this.items.length, done, pending: this.items.length - done };
  }
}
