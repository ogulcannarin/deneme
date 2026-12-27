import { VoteService, NotFoundError } from './vote_service';

export function handle(
  service: VoteService,
  req: { method: string; path: string; body?: Record<string, unknown> },
): { status: number; body: Record<string, unknown> } {
  const segs = req.path.split('/');
  if (segs.length < 2 || segs[0] !== '' || segs[1] !== 'polls') {
    return notFound();
  }
  const method = req.method;
  if (segs.length === 2) {
    if (method === 'POST') {
      return createPoll(service, req.body ?? {});
    }
    return notFound();
  }
  const idSeg = segs[2] ?? '';
  if (!/^\d+$/.test(idSeg)) {
    return notFound();
  }
  const id = Number(idSeg);
  if (segs.length === 3) {
    if (method === 'GET') {
      return getPoll(service, id);
    }
    return notFound();
  }
  if (segs.length === 4 && method === 'POST') {
    if (segs[3] === 'votes') {
      return castVote(service, id, req.body ?? {});
    }
    if (segs[3] === 'close') {
      return closePoll(service, id);
    }
  }
  return notFound();
}

function err(status: number, message: string): { status: number; body: Record<string, unknown> } {
  return { status, body: { error: message } };
}

function notFound(): { status: number; body: Record<string, unknown> } {
  return err(404, 'not found');
}

function createPoll(
  service: VoteService,
  body: Record<string, unknown>,
): { status: number; body: Record<string, unknown> } {
  const question = body.question;
  const options = body.options;
  if (typeof question !== 'string' || !Array.isArray(options)) {
    return err(400, 'invalid poll data');
  }
  let endsAt: Date | undefined;
  if (body.endsAt !== undefined) {
    if (typeof body.endsAt !== 'string') {
      return err(400, 'invalid poll data');
    }
    const parsed = new Date(body.endsAt);
    if (Number.isNaN(parsed.getTime())) {
      return err(400, 'invalid poll data');
    }
    endsAt = parsed;
  }
  try {
    const id = service.create(question, options as string[], endsAt);
    return { status: 201, body: { id } };
  } catch (e) {
    if (e instanceof RangeError) {
      return err(400, 'invalid poll data');
    }
    throw e;
  }
}

function pollExists(service: VoteService, id: number): boolean {
  try {
    service.isOpen(id);
    return true;
  } catch (e) {
    if (e instanceof NotFoundError) {
      return false;
    }
    throw e;
  }
}

function castVote(
  service: VoteService,
  id: number,
  body: Record<string, unknown>,
): { status: number; body: Record<string, unknown> } {
  if (!pollExists(service, id)) {
    return err(404, 'poll not found');
  }
  const voter = body.voter;
  const option = body.option;
  if (typeof voter !== 'string' || typeof option !== 'string') {
    return err(409, 'invalid vote');
  }
  let firstVote: boolean;
  try {
    firstVote = service.vote(id, voter, option);
  } catch (e) {
    if (e instanceof NotFoundError) {
      return err(404, 'poll not found');
    }
    if (e instanceof RangeError) {
      return err(409, 'invalid vote');
    }
    throw e;
  }
  return { status: firstVote ? 201 : 200, body: { results: service.results(id) } };
}

function closePoll(
  service: VoteService,
  id: number,
): { status: number; body: Record<string, unknown> } {
  try {
    service.close(id);
    return { status: 200, body: { winner: service.winner(id) } };
  } catch (e) {
    if (e instanceof NotFoundError) {
      return err(404, 'poll not found');
    }
    throw e;
  }
}

function getPoll(
  service: VoteService,
  id: number,
): { status: number; body: Record<string, unknown> } {
  try {
    return {
      status: 200,
      body: {
        question: service.question(id),
        open: service.isOpen(id),
        results: service.results(id),
      },
    };
  } catch (e) {
    if (e instanceof NotFoundError) {
      return err(404, 'poll not found');
    }
    throw e;
  }
}
