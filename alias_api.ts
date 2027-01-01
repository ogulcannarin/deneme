import { AliasService, NotFoundError } from "./alias_service";

export interface Res {
  status: number;
  body: Record<string, unknown>;
}

function fail(status: number, message: string): Res {
  return { status, body: { error: message } };
}

function notFound(message: string): Res {
  return fail(404, message);
}

function isSegment(s: string): boolean {
  return s.length > 0 && !s.includes("/");
}

function createLink(service: AliasService, body: Record<string, unknown> | undefined): Res {
  if (body === undefined) {
    return fail(400, "body is required");
  }
  const url = body.url;
  if (typeof url !== "string") {
    return fail(400, "url must be a string");
  }
  const code = body.code;
  if (code !== undefined && typeof code !== "string") {
    return fail(400, "code must be a string");
  }
  try {
    const created = code === undefined ? service.shorten(url) : service.shorten(url, code);
    return { status: 201, body: { code: created } };
  } catch (e) {
    if (e instanceof RangeError) {
      return fail(400, e.message);
    }
    throw e;
  }
}

function resolveLink(service: AliasService, code: string): Res {
  try {
    const location = service.resolve(code);
    return { status: 302, body: { location } };
  } catch (e) {
    if (e instanceof NotFoundError) {
      return notFound(e.message);
    }
    throw e;
  }
}

function stats(service: AliasService, code: string): Res {
  try {
    const url = service.target(code);
    const hits = service.hits(code);
    return { status: 200, body: { code, url, hits } };
  } catch (e) {
    if (e instanceof NotFoundError) {
      return notFound(e.message);
    }
    throw e;
  }
}

function removeLink(service: AliasService, code: string): Res {
  try {
    service.remove(code);
    return { status: 200, body: { deleted: code } };
  } catch (e) {
    if (e instanceof NotFoundError) {
      return notFound(e.message);
    }
    throw e;
  }
}

function retargetLink(
  service: AliasService,
  code: string,
  body: Record<string, unknown> | undefined
): Res {
  const url = body === undefined ? undefined : body.url;
  if (typeof url !== "string") {
    return fail(400, "url must be a string");
  }
  try {
    service.retarget(code, url);
    return { status: 200, body: { code, url } };
  } catch (e) {
    if (e instanceof NotFoundError) {
      return notFound(e.message);
    }
    if (e instanceof RangeError) {
      return fail(400, e.message);
    }
    throw e;
  }
}

function historyLink(service: AliasService, code: string): Res {
  try {
    const history = service.history(code);
    return { status: 200, body: { code, history } };
  } catch (e) {
    if (e instanceof NotFoundError) {
      return notFound(e.message);
    }
    throw e;
  }
}

export function handle(
  service: AliasService,
  req: { method: string; path: string; body?: Record<string, unknown> }
): Res {
  const method = req.method;
  const path = req.path;

  if (path === "/links") {
    if (method === "POST") {
      return createLink(service, req.body);
    }
    return notFound("not found");
  }

  const prefix = "/links/";
  if (!path.startsWith(prefix)) {
    return notFound("not found");
  }
  const rest = path.slice(prefix.length);

  if (rest.endsWith("/stats")) {
    const code = rest.slice(0, rest.length - "/stats".length);
    if (method === "GET" && isSegment(code)) {
      return stats(service, code);
    }
    return notFound("not found");
  }

  if (rest.endsWith("/target")) {
    const code = rest.slice(0, rest.length - "/target".length);
    if (method === "POST" && isSegment(code)) {
      return retargetLink(service, code, req.body);
    }
    return notFound("not found");
  }

  if (rest.endsWith("/history")) {
    const code = rest.slice(0, rest.length - "/history".length);
    if (method === "GET" && isSegment(code)) {
      return historyLink(service, code);
    }
    return notFound("not found");
  }

  if (!isSegment(rest)) {
    return notFound("not found");
  }

  if (method === "GET") {
    return resolveLink(service, rest);
  }
  if (method === "DELETE") {
    return removeLink(service, rest);
  }
  return notFound("not found");
}
