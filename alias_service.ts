export class NotFoundError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "NotFoundError";
  }
}

export interface Entry {
  url: string;
  hits: number;
}

interface Link {
  url: string;
  opens: number;
  past: Entry[];
}

function checkUrl(url: string): void {
  if (typeof url !== "string" || !(url.startsWith("http://") || url.startsWith("https://"))) {
    throw new RangeError("url must start with http:// or https://");
  }
}

export class AliasService {
  private readonly links = new Map<string, Link>();

  shorten(url: string, code?: string): string {
    checkUrl(url);
    if (code !== undefined) {
      if (!/^[a-z0-9]{3,12}$/.test(code)) {
        throw new RangeError("code must be 3-12 characters of a-z and 0-9");
      }
      if (this.links.has(code)) {
        throw new RangeError("code already in use: " + code);
      }
      this.links.set(code, { url, opens: 0, past: [] });
      return code;
    }
    let n = 1;
    while (this.links.has("lnk" + n)) {
      n++;
    }
    const generated = "lnk" + n;
    this.links.set(generated, { url, opens: 0, past: [] });
    return generated;
  }

  resolve(code: string): string {
    const link = this.find(code);
    link.opens += 1;
    return link.url;
  }

  target(code: string): string {
    return this.find(code).url;
  }

  hits(code: string): number {
    const link = this.find(code);
    let total = link.opens;
    for (const entry of link.past) {
      total += entry.hits;
    }
    return total;
  }

  retarget(code: string, url: string): void {
    const link = this.find(code);
    checkUrl(url);
    link.past.push({ url: link.url, hits: link.opens });
    link.url = url;
    link.opens = 0;
  }

  history(code: string): Entry[] {
    const link = this.find(code);
    return link.past.map((entry) => ({ url: entry.url, hits: entry.hits }));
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
