export class NotFoundError extends Error {}

interface Poll {
  question: string;
  options: string[];
  counts: Map<string, number>;
  voters: Map<string, string>;
  open: boolean;
  endsAt: number | undefined;
}

function isBlank(s: string): boolean {
  return s.trim().length === 0;
}

function bump(poll: Poll, option: string, delta: number): void {
  poll.counts.set(option, (poll.counts.get(option) ?? 0) + delta);
}

export class VoteService {
  private readonly polls = new Map<number, Poll>();
  private nextId = 1;
  private readonly clock: () => number;

  constructor(clock?: () => number) {
    this.clock = clock ?? (() => Date.now());
  }

  create(question: string, options: string[], endsAt?: Date): number {
    if (typeof question !== 'string' || isBlank(question)) {
      throw new RangeError('question must not be blank');
    }
    if (!Array.isArray(options)) {
      throw new RangeError('options must be an array');
    }
    if (options.length < 2) {
      throw new RangeError('at least two options are required');
    }
    const seen = new Set<string>();
    for (const opt of options) {
      if (typeof opt !== 'string' || isBlank(opt)) {
        throw new RangeError('option must not be blank');
      }
      const key = opt.trim();
      if (seen.has(key)) {
        throw new RangeError('duplicate option');
      }
      seen.add(key);
    }
    let endsAtMs: number | undefined;
    if (endsAt !== undefined) {
      const ms = endsAt.getTime();
      if (Number.isNaN(ms)) {
        throw new RangeError('endsAt must be a valid date');
      }
      endsAtMs = ms;
    }
    const id = this.nextId;
    this.nextId += 1;
    const counts = new Map<string, number>();
    for (const opt of options) {
      counts.set(opt, 0);
    }
    this.polls.set(id, {
      question,
      options: options.slice(),
      counts,
      voters: new Map<string, string>(),
      open: true,
      endsAt: endsAtMs,
    });
    return id;
  }

  /**
   * Records a vote. Returns true for a voter's first vote; returns false when
   * the voter had already voted (their previous vote is replaced).
   */
  vote(pollId: number, voter: string, option: string): boolean {
    const poll = this.get(pollId);
    if (typeof option !== 'string' || !poll.counts.has(option)) {
      throw new RangeError('unknown option');
    }
    if (typeof voter !== 'string' || isBlank(voter)) {
      throw new RangeError('voter must not be blank');
    }
    if (this.isClosed(poll)) {
      throw new RangeError('poll is closed');
    }
    const previous = poll.voters.get(voter);
    if (previous === undefined) {
      poll.voters.set(voter, option);
      bump(poll, option, 1);
      return true;
    }
    if (previous !== option) {
      bump(poll, previous, -1);
      bump(poll, option, 1);
      poll.voters.set(voter, option);
    }
    return false;
  }

  close(pollId: number): void {
    this.get(pollId).open = false;
  }

  results(pollId: number): Record<string, number> {
    const poll = this.get(pollId);
    const out: Record<string, number> = {};
    for (const opt of poll.options) {
      out[opt] = poll.counts.get(opt) ?? 0;
    }
    return out;
  }

  winner(pollId: number): string | null {
    const poll = this.get(pollId);
    let total = 0;
    let best = -1;
    let bestOpt: string | null = null;
    let ties = 0;
    for (const opt of poll.options) {
      const c = poll.counts.get(opt) ?? 0;
      total += c;
      if (c > best) {
        best = c;
        bestOpt = opt;
        ties = 1;
      } else if (c === best) {
        ties += 1;
      }
    }
    if (total === 0 || ties > 1) {
      return null;
    }
    return bestOpt;
  }

  isOpen(pollId: number): boolean {
    return !this.isClosed(this.get(pollId));
  }

  question(pollId: number): string {
    return this.get(pollId).question;
  }

  private isClosed(poll: Poll): boolean {
    if (!poll.open) {
      return true;
    }
    return poll.endsAt !== undefined && this.clock() >= poll.endsAt;
  }

  private get(pollId: number): Poll {
    const poll = this.polls.get(pollId);
    if (poll === undefined) {
      throw new NotFoundError('poll not found');
    }
    return poll;
  }
}
