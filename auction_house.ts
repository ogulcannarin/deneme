export class AuctionError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'AuctionError';
  }
}

interface Bid {
  max: number;
  seq: number;
}

interface Item {
  startPrice: number;
  increment: number;
  reserve: number;
  open: boolean;
  bids: Map<string, Bid>;
  seq: number;
}

interface Leader {
  bidder: string;
  max: number;
  seq: number;
}

function isPositiveInt(n: unknown): n is number {
  return typeof n === 'number' && Number.isInteger(n) && n > 0;
}

function isNonNegInt(n: unknown): n is number {
  return typeof n === 'number' && Number.isInteger(n) && n >= 0;
}

function leaderOf(item: Item): Leader | null {
  let best: Leader | null = null;
  for (const [bidder, bid] of item.bids) {
    if (
      best === null ||
      bid.max > best.max ||
      (bid.max === best.max && bid.seq < best.seq)
    ) {
      best = { bidder, max: bid.max, seq: bid.seq };
    }
  }
  return best;
}

function currentPrice(item: Item): number | null {
  if (item.bids.size === 0) {
    return null;
  }
  if (item.bids.size === 1) {
    return item.startPrice;
  }
  const leader = leaderOf(item);
  if (leader === null) {
    return null;
  }
  let runnerUp: number | null = null;
  for (const [bidder, bid] of item.bids) {
    if (bidder === leader.bidder) {
      continue;
    }
    if (runnerUp === null || bid.max > runnerUp) {
      runnerUp = bid.max;
    }
  }
  const others = runnerUp === null ? item.startPrice : runnerUp + item.increment;
  return Math.min(leader.max, others);
}

export class AuctionHouse {
  private items: Map<string, Item> = new Map();

  private getItem(itemId: string): Item {
    const item = this.items.get(itemId);
    if (item === undefined) {
      throw new AuctionError(`unknown item: ${itemId}`);
    }
    return item;
  }

  open(itemId: string, startPrice: number, increment: number, reserve: number = 0): void {
    if (!isPositiveInt(startPrice)) {
      throw new AuctionError('startPrice must be a positive integer');
    }
    if (!isPositiveInt(increment)) {
      throw new AuctionError('increment must be a positive integer');
    }
    if (!isNonNegInt(reserve)) {
      throw new AuctionError('reserve must be a non-negative integer');
    }
    if (this.items.has(itemId)) {
      throw new AuctionError(`item already opened: ${itemId}`);
    }
    this.items.set(itemId, {
      startPrice,
      increment,
      reserve,
      open: true,
      bids: new Map(),
      seq: 0,
    });
  }

  bid(itemId: string, bidder: string, maxAmount: number): void {
    const item = this.getItem(itemId);
    if (!item.open) {
      throw new AuctionError(`item is closed: ${itemId}`);
    }
    if (typeof maxAmount !== 'number' || !Number.isInteger(maxAmount)) {
      throw new AuctionError('maxAmount must be an integer');
    }
    const leader = leaderOf(item);
    if (leader !== null && leader.bidder === bidder) {
      if (maxAmount <= leader.max) {
        throw new AuctionError('leading bidder must raise their maximum');
      }
    } else if (item.bids.size === 0) {
      if (maxAmount < item.startPrice) {
        throw new AuctionError('maximum below start price');
      }
    } else {
      const price = currentPrice(item);
      const required = (price as number) + item.increment;
      if (maxAmount < required) {
        throw new AuctionError('maximum below price plus increment');
      }
    }
    item.seq += 1;
    item.bids.set(bidder, { max: maxAmount, seq: item.seq });
  }

  status(itemId: string): { leader: string | null; price: number | null; open: boolean; reserveMet: boolean } {
    const item = this.getItem(itemId);
    const leader = leaderOf(item);
    return {
      leader: leader === null ? null : leader.bidder,
      price: currentPrice(item),
      open: item.open,
      reserveMet: leader !== null && leader.max >= item.reserve,
    };
  }

  close(itemId: string): { winner: string | null; price: number | null } {
    const item = this.getItem(itemId);
    if (!item.open) {
      throw new AuctionError(`item already closed: ${itemId}`);
    }
    item.open = false;
    const leader = leaderOf(item);
    if (leader === null || leader.max < item.reserve) {
      return { winner: null, price: null };
    }
    const price = currentPrice(item) as number;
    return { winner: leader.bidder, price: Math.max(price, item.reserve) };
  }
}
