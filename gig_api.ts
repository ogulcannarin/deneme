import { GigService, NotFoundError } from "./gig_service";

export type Request = { method: string; path: string; body?: Record<string, unknown> };
export type Response = { status: number; body: Record<string, unknown> };

function fail(status: number, message: string): Response {
  return { status, body: { error: message } };
}

function notFound(): Response {
  return fail(404, "not found");
}

function parseId(seg: string | undefined): number | null {
  if (seg === undefined || !/^\d+$/.test(seg)) {
    return null;
  }
  const n = Number(seg);
  return Number.isSafeInteger(n) ? n : null;
}

function gigExists(service: GigService, id: number): boolean {
  try {
    service.info(id);
    return true;
  } catch (e) {
    if (e instanceof NotFoundError) {
      return false;
    }
    throw e;
  }
}

function createGigRoute(service: GigService, body: Record<string, unknown> | undefined): Response {
  const data = body ?? {};
  const name = data.name;
  const capacity = data.capacity;
  if (typeof name !== "string" || typeof capacity !== "number") {
    return fail(400, "name and capacity are required");
  }
  try {
    const id = service.createGig(name, capacity);
    return { status: 201, body: { id } };
  } catch (e) {
    if (e instanceof RangeError) {
      return fail(400, e.message);
    }
    throw e;
  }
}

function bookRoute(service: GigService, id: number, body: Record<string, unknown> | undefined): Response {
  if (!gigExists(service, id)) {
    return fail(404, "gig not found");
  }
  const person = body?.person;
  if (typeof person !== "string") {
    return fail(409, "person is required");
  }
  try {
    service.book(id, person);
  } catch (e) {
    if (e instanceof RangeError) {
      return fail(409, e.message);
    }
    if (e instanceof NotFoundError) {
      return fail(404, "gig not found");
    }
    throw e;
  }
  const remaining = service.info(id).remaining;
  return { status: 201, body: { remaining } };
}

function cancelRoute(service: GigService, id: number, rawPerson: string): Response {
  if (!gigExists(service, id)) {
    return fail(404, "gig not found");
  }
  let person: string;
  try {
    person = decodeURIComponent(rawPerson);
  } catch {
    return fail(409, "person is not booked");
  }
  try {
    service.cancel(id, person);
  } catch (e) {
    if (e instanceof RangeError) {
      return fail(409, e.message);
    }
    if (e instanceof NotFoundError) {
      return fail(404, "gig not found");
    }
    throw e;
  }
  const remaining = service.info(id).remaining;
  return { status: 200, body: { remaining } };
}

function getGigRoute(service: GigService, id: number): Response {
  try {
    const info = service.info(id);
    return { status: 200, body: { ...info } };
  } catch (e) {
    if (e instanceof NotFoundError) {
      return fail(404, "gig not found");
    }
    throw e;
  }
}

export function handle(service: GigService, req: Request): Response {
  const segs = req.path.split("/");
  if (segs.length < 2 || segs[0] !== "") {
    return notFound();
  }
  const parts = segs.slice(1);
  const method = req.method;

  if (parts.length === 1 && parts[0] === "gigs") {
    if (method === "POST") {
      return createGigRoute(service, req.body);
    }
    return notFound();
  }

  if (parts[0] !== "gigs") {
    return notFound();
  }

  const id = parseId(parts[1]);
  if (id === null) {
    return notFound();
  }

  if (parts.length === 2) {
    if (method === "GET") {
      return getGigRoute(service, id);
    }
    return notFound();
  }

  if (parts.length === 3 && parts[2] === "bookings" && method === "POST") {
    return bookRoute(service, id, req.body);
  }

  if (parts.length === 4 && parts[2] === "bookings" && method === "DELETE") {
    return cancelRoute(service, id, parts[3] ?? "");
  }

  return notFound();
}
