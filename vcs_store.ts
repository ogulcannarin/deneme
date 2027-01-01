import { hashText } from './vcs_hash';

export type Files = Record<string, string>;

export class NotFoundError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'NotFoundError';
  }
}

export class ObjectStore {
  private readonly blobs = new Map<string, string>();

  putBlob(content: string): string {
    const base = hashText(content);
    for (let k = 0; ; k++) {
      const id = k === 0 ? base : `${base}-${k}`;
      const existing = this.blobs.get(id);
      if (existing === undefined) {
        this.blobs.set(id, content);
        return id;
      }
      if (existing === content) return id;
    }
  }

  getBlob(id: string): string {
    const v = this.blobs.get(id);
    if (v === undefined) throw new NotFoundError(`unknown blob ${id}`);
    return v;
  }

  blobCount(): number {
    return this.blobs.size;
  }
}
