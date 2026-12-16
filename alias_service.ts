export class NotFoundError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "NotFoundError";
  }
}

interface Link {
  url: string;
  hits: number;
}

export class AliasService {
  private readonly links = new Map<string, Link>();

  shorten(url: string, code?: string): string {
    if (typeof url !== "string" || !(url.startsWith("http://") || url.startsWith("https://"))) {
      throw new RangeError("url must start with http:// or https://");
    }
    if (code !== undefined) {
      if (!/^[a-z0-9]{3,12}$/.test(code)) {
        throw new RangeError("code must be 3-12 characters of a-z and 0-9");
      }
      if (this.links.has(code)) {
        throw new RangeError("code already in use: " + code);
      }
      this.links.set(code, { url, hits: 0 });
      return code;
    }
    let n = 1;
    while (this.links.has("lnk" + n)) {
      n++;
    }
    const generated = "lnk" + n;
    this.links.set(generated, { url, hits: 0 });
    return generated;
  }

  resolve(code: string): string {
    const link = this.find(code);
    link.hits += 1;
    return link.url;
  }

  target(code: string): string {
    return this.find(code).url;
  }

  hits(code: string): number {
    return this.find(code).hits;
  }

  remove(code: string): void {
    this.find(code);
    this.links.delete(code);
  }

  private find(code: string): Link {
    const link = this.links.get(code);
    if (link === undefined) {
      throw new NotFoundError("unknown code: " + code);
    }
    return link;
  }
}
