import { Person } from './person_record';
import { PersonRepo } from './person_repo';

export class PersonService {
  public repo: PersonRepo;

  constructor(repo: PersonRepo) {
    this.repo = repo;
  }

  register(name: string, phone: string): Person {
    const all = this.repo.all();
    const nextId = all.length === 0 ? 1 : all[all.length - 1].id + 1;
    const p = new Person(nextId, name, phone);
    if (all.some((x) => x.phone === phone)) {
      throw new RangeError('phone already registered');
    }
    this.repo.add(p);
    return p;
  }

  rename(id: number, name: string): Person {
    const old = this.repo.get(id);
    const p = new Person(id, name, old.phone);
    this.repo.update(p);
    return p;
  }

  remove(id: number): void {
    this.repo.remove(id);
  }

  search(prefix: string): Person[] {
    const lower = prefix.toLowerCase();
    return this.repo
      .all()
      .filter(
        (p) =>
          p.name.toLowerCase().startsWith(lower) || p.phone.startsWith(prefix),
      )
      .sort((a, b) => {
        const ka = a.name.toLowerCase();
        const kb = b.name.toLowerCase();
        if (ka < kb) return -1;
        if (ka > kb) return 1;
        return a.id - b.id;
      });
  }

  exportText(): string {
    return this.repo.dump();
  }

  importText(text: string): void {
    const loaded = PersonRepo.load(text);
    for (const p of this.repo.all()) {
      this.repo.remove(p.id);
    }
    for (const p of loaded.all()) {
      this.repo.add(p);
    }
  }
}
