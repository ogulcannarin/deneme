import { GigService, NotFoundError } from './recital_service';

export interface Res {
  status: number;
  body: Record<string, unknown>;
}

function errorBody(e: unknown): Record<string, unknown> {
  return { error: e instanceof Error ? e.message : String(e) };
}

function parseId(segment: string): number | null {
  if (!/^\d+$/.test(segment)) {
    return null;
  }
  return Number(segment);
}

function decodeSegment(segment: string): string {
  try {
    return decodeURIComponent(segment);
  } catch {
    return segment;
  }
}

export function handle(
  service: GigService,
  req: { method: string; path: string; body?: Record<string, unknown> },
): Res {
  const parts = req.path.split('/');
  const notFound: Res = { status: 404, body: { error: 'not found' } };

  // POST /gigs
  if (req.method === 'POST' && parts.length === 2 && parts[0] === '' && parts[1] === 'gigs') {
    const name = req.body?.name;
    const capacity = req.body?.capacity;
    if (typeof name !== 'string' || typeof capacity !== 'number') {
      return { status: 400, body: { error: 'invalid gig data' } };
    }
    try {
      const id = service.createGig(name, capacity);
      return { status: 201, body: { id } };
    } catch (e) {
      return { status: 400, body: errorBody(e) };
    }
  }

  if (parts.length >= 3 && parts[0] === '' && parts[1] === 'gigs') {
    const id = parseId(parts[2]);
    if (id === null) {
      return notFound;
    }

    // POST /gigs/<id>/bookings
    if (req.method === 'POST' && parts.length === 4 && parts[3] === 'bookings') {
      const person = req.body?.person;
      try {
        service.book(id, typeof person === 'string' ? person : '');
        return { status: 201, body: { remaining: service.info(id).remaining } };
      } catch (e) {
        if (e instanceof NotFoundError) {
          return { status: 404, body: errorBody(e) };
        }
        return { status: 409, body: errorBody(e) };
      }
    }

    // DELETE /gigs/<id>/bookings/<person>
    if (req.method === 'DELETE' && parts.length === 5 && parts[3] === 'bookings') {
      const person = decodeSegment(parts[4]);
      try {
        service.cancel(id, person);
        return { status: 200, body: { remaining: service.info(id).remaining } };
      } catch (e) {
        if (e instanceof NotFoundError) {
          return { status: 404, body: errorBody(e) };
        }
        return { status: 409, body: errorBody(e) };
      }
    }

    // GET /gigs/<id>
    if (req.method === 'GET' && parts.length === 3) {
      try {
        const info = service.info(id);
        return { status: 200, body: { ...info } };
      } catch (e) {
        if (e instanceof NotFoundError) {
          return { status: 404, body: errorBody(e) };
        }
        return { status: 404, body: errorBody(e) };
      }
    }
  }

  return notFound;
}
