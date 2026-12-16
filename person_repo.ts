import { Person } from './person_record';

export class NotFoundError extends Error {}

export class PersonRepo {
  private readonly items: Map<number, Person> = new Map<number, Person>();

  add(p: Person): void {
    if (this.items.has(p.id)) {
      throw new RangeError('duplicate id: ' + p.id);
    }
    this.items.set(p.id, p);
  }

  get(id: number): Person {
    const p = this.items.get(id);
    if (p === undefined) {
      throw new NotFoundError('not found: ' + id);
    }
    return p;
  }

  update(p: Person): void {
    if (!this.items.has(p.id)) {
      throw new NotFoundError('not found: ' + p.id);
    }
    this.items.set(p.id, p);
  }

  remove(id: number): void {
    if (!this.items.has(id)) {
      throw new NotFoundError('not found: ' + id);
    }
    this.items.delete(id);
  }

  all(): Person[] {
    return Array.from(this.items.values()).sort((a, b) => a.id - b.id);
  }

  dump(): string {
    return this.all()
      .map((p) => `${p.id}|${p.name}|${p.phone}`)
      .join('\n');
  }

  static load(text: string): PersonRepo {
    const repo = new PersonRepo();
    if (text === '') {
      return repo;
    }
    if (text.endsWith('\n')) {
      throw new RangeError('trailing newline not allowed');
    }
    const lines = text.split('\n');
    for (const line of lines) {
      const parts = line.split('|');
      if (parts.length !== 3) {
        throw new RangeError('line must have 3 fields');
      }
      const [idText, name, phone] = parts;
      if (!/^\d+$/.test(idText)) {
        throw new RangeError('id must be an integer');
      }
      const id = Number(idText);
      const p = new Person(id, name, phone);
      if (repo.items.has(id)) {
        throw new RangeError('duplicate id: ' + id);
      }
      repo.items.set(id, p);
    }
    return repo;
  }
}
