export class CookieError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'CookieError';
  }
}

export type ParsedCookie = {
  name: string;
  value: string;
  domain: string | null;
  path: string | null;
  maxAge: number | null;
  secure: boolean;
  httpOnly: boolean;
};

export function parseSetCookie(header: string): ParsedCookie {
  const parts = header.split(';').map((p) => p.trim());
  const first = parts[0] ?? '';
  const eq = first.indexOf('=');
  if (eq < 0) {
    throw new CookieError("missing '=' in cookie pair");
  }
  const name = first.slice(0, eq).trim();
  if (name === '') {
    throw new CookieError('empty cookie name');
  }
  const value = first.slice(eq + 1).trim();

  let domain: string | null = null;
  let path: string | null = null;
  let maxAge: number | null = null;
  let secure = false;
  let httpOnly = false;

  for (let i = 1; i < parts.length; i++) {
    const part = parts[i] ?? '';
    if (part === '') continue;
    const e = part.indexOf('=');
    const attrName = (e < 0 ? part : part.slice(0, e)).trim().toLowerCase();
    const attrValue = e < 0 ? '' : part.slice(e + 1).trim();
    switch (attrName) {
      case 'domain': {
        let d = attrValue;
        if (d.startsWith('.')) d = d.slice(1);
        d = d.toLowerCase();
        if (d !== '') domain = d;
        break;
      }
      case 'path':
        if (attrValue.startsWith('/')) path = attrValue;
        break;
      case 'max-age':
        if (/^-?\d+$/.test(attrValue)) maxAge = Number(attrValue);
        break;
      case 'secure':
        secure = true;
        break;
      case 'httponly':
        httpOnly = true;
        break;
      default:
        break;
    }
  }

  return { name, value, domain, path, maxAge, secure, httpOnly };
}

function domainMatches(host: string, domain: string): boolean {
  return host === domain || host.endsWith('.' + domain);
}

function defaultPath(requestPath: string): string {
  if (!requestPath.startsWith('/')) return '/';
  const idx = requestPath.lastIndexOf('/');
  if (idx <= 0) return '/';
  return requestPath.slice(0, idx);
}

function pathMatches(cookiePath: string, requestPath: string): boolean {
  if (requestPath === cookiePath) return true;
  if (!requestPath.startsWith(cookiePath)) return false;
  if (cookiePath.endsWith('/')) return true;
  return requestPath.charAt(cookiePath.length) === '/';
}

type StoredCookie = {
  name: string;
  value: string;
  domain: string;
  hostOnly: boolean;
  path: string;
  secure: boolean;
  expiresAt: number | null;
  created: number;
};

export class CookieJar {
  private cookies: StoredCookie[] = [];
  private counter = 0;

  setCookie(header: string, host: string, path: string, now: number): boolean {
    const parsed = parseSetCookie(header);
    const reqHost = host.toLowerCase();

    let domain: string;
    let hostOnly: boolean;
    if (parsed.domain !== null) {
      if (!domainMatches(reqHost, parsed.domain)) return false;
      domain = parsed.domain;
      hostOnly = false;
    } else {
      domain = reqHost;
      hostOnly = true;
    }

    const cPath = parsed.path ?? defaultPath(path);
    const idx = this.cookies.findIndex(
      (c) => c.name === parsed.name && c.domain === domain && c.path === cPath,
    );

    if (parsed.maxAge !== null && parsed.maxAge <= 0) {
      if (idx >= 0) this.cookies.splice(idx, 1);
      return false;
    }

    const expiresAt = parsed.maxAge !== null ? now + parsed.maxAge : null;

    const existing = idx >= 0 ? this.cookies[idx] : undefined;
    if (existing) {
      existing.value = parsed.value;
      existing.secure = parsed.secure;
      existing.hostOnly = hostOnly;
      existing.expiresAt = expiresAt;
    } else {
      this.cookies.push({
        name: parsed.name,
        value: parsed.value,
        domain,
        hostOnly,
        path: cPath,
        secure: parsed.secure,
        expiresAt,
        created: this.counter++,
      });
    }
    return true;
  }

  cookieHeader(host: string, path: string, secure: boolean, now: number): string {
    const reqHost = host.toLowerCase();
    const matching = this.cookies.filter(
      (c) =>
        (c.hostOnly ? reqHost === c.domain : domainMatches(reqHost, c.domain)) &&
        (c.expiresAt === null || now < c.expiresAt) &&
        (!c.secure || secure === true) &&
        pathMatches(c.path, path),
    );
    matching.sort((a, b) => b.path.length - a.path.length || a.created - b.created);
    return matching.map((c) => `${c.name}=${c.value}`).join('; ');
  }
}
