import { describe, it, expect } from 'vitest';
import { AuctionHouse, AuctionError } from './auction_house';

describe('auction house', () => {
  it('AuctionError instances are Error instances carrying the given message', () => {
    const e = new AuctionError('boom');
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(AuctionError);
    expect(e.message).toBe('boom');
  });

  it('AuctionHouse can be created without arguments and reports an unknown item as AuctionError', () => {
    const h = new AuctionHouse();
    expect(() => h.status('nope')).toThrow(AuctionError);
  });

  it('open without a reserve argument uses reserve 0, so a bid at the start price already meets the reserve', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 100);
    expect(h.status('a').reserveMet).toBe(true);
  });

  it('open rejects a start price that is zero, negative or not an integer with AuctionError, and accepts 1', () => {
    const h = new AuctionHouse();
    expect(() => h.open('a', 0, 10)).toThrow(AuctionError);
    expect(() => h.open('b', -1, 10)).toThrow(AuctionError);
    expect(() => h.open('c', 1.5, 10)).toThrow(AuctionError);
    h.open('d', 1, 10);
    expect(h.status('d').open).toBe(true);
  });

  it('open rejects an increment that is zero, negative or not an integer with AuctionError, and accepts 1', () => {
    const h = new AuctionHouse();
    expect(() => h.open('a', 100, 0)).toThrow(AuctionError);
    expect(() => h.open('b', 100, -5)).toThrow(AuctionError);
    expect(() => h.open('c', 100, 2.5)).toThrow(AuctionError);
    h.open('d', 100, 1);
    expect(h.status('d').open).toBe(true);
  });

  it('open rejects a reserve that is negative or not an integer with AuctionError, and accepts 0', () => {
    const h = new AuctionHouse();
    expect(() => h.open('a', 100, 10, -1)).toThrow(AuctionError);
    expect(() => h.open('b', 100, 10, 0.5)).toThrow(AuctionError);
    h.open('c', 100, 10, 0);
    expect(h.status('c').open).toBe(true);
  });

  it('opening an item id a second time throws AuctionError, even with the same terms', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    expect(() => h.open('a', 100, 10)).toThrow(AuctionError);
    expect(() => h.open('a', 200, 20)).toThrow(AuctionError);
  });

  it('bid on an unknown item throws AuctionError', () => {
    const h = new AuctionHouse();
    expect(() => h.bid('zz', 'A', 100)).toThrow(AuctionError);
  });

  it('bid on a closed item throws AuctionError', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 500);
    h.close('a');
    expect(() => h.bid('a', 'B', 600)).toThrow(AuctionError);
  });

  it('a leading bidder must raise their own maximum: an equal or lower maximum throws AuctionError, a higher one is accepted', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 500);
    expect(() => h.bid('a', 'A', 500)).toThrow(AuctionError);
    expect(() => h.bid('a', 'A', 499)).toThrow(AuctionError);
    h.bid('a', 'A', 501);
    const s = h.status('a');
    expect(s.leader).toBe('A');
    expect(s.price).toBe(100);
  });

  it('with no bids yet a maximum below the start price throws AuctionError, and a maximum equal to the start price is accepted', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    expect(() => h.bid('a', 'A', 99)).toThrow(AuctionError);
    h.bid('a', 'A', 100);
    const s = h.status('a');
    expect(s.leader).toBe('A');
    expect(s.price).toBe(100);
  });

  it('a non-leading bidder must offer at least price plus increment: 109 throws and 110 is accepted when the price is 100 and increment 10', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 500);
    expect(() => h.bid('a', 'B', 109)).toThrow(AuctionError);
    h.bid('a', 'B', 110);
    const s = h.status('a');
    expect(s.leader).toBe('A');
    expect(s.price).toBe(120);
  });

  it('a rejected bid leaves status and the close outcome unchanged', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 500);
    const before = h.status('a');
    expect(() => h.bid('a', 'B', 109)).toThrow(AuctionError);
    expect(h.status('a')).toEqual(before);
    expect(h.close('a')).toEqual({ winner: 'A', price: 100 });
  });

  it('a non-leading bidder may bid lower than their earlier maximum, and the new lower value replaces it', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 500);
    h.bid('a', 'B', 600);
    h.bid('a', 'A', 520);
    const s = h.status('a');
    expect(s.leader).toBe('B');
    expect(s.price).toBe(530);
  });

  it('a latest accepted bid of a bidder replaces their earlier maximum, so the leader and price follow the new maximum', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 500);
    h.bid('a', 'B', 600);
    h.bid('a', 'A', 700);
    const s = h.status('a');
    expect(s.leader).toBe('A');
    expect(s.price).toBe(610);
  });

  it('equal maxima: the bidder who placed the maximum first keeps the lead', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 600);
    h.bid('a', 'B', 500);
    expect(h.status('a').leader).toBe('A');
    expect(h.status('a').price).toBe(510);
    h.bid('a', 'B', 600);
    const s = h.status('a');
    expect(s.leader).toBe('A');
    expect(s.price).toBe(600);
  });

  it('a single bidder leads at the start price whatever the maximum', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 900);
    const s = h.status('a');
    expect(s.leader).toBe('A');
    expect(s.price).toBe(100);
  });

  it('with several bidders the leader pays the leader maximum when that is below the runner-up maximum plus increment', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 500);
    h.bid('a', 'B', 495);
    const s = h.status('a');
    expect(s.leader).toBe('A');
    expect(s.price).toBe(500);
  });

  it('worked example: open lamp 100/10; A 500 leads at 100; B 300 gives A 310; B 600 gives B 510; A 600 leaves B leading at 600', () => {
    const h = new AuctionHouse();
    h.open('lamp', 100, 10);
    h.bid('lamp', 'A', 500);
    expect(h.status('lamp').leader).toBe('A');
    expect(h.status('lamp').price).toBe(100);
    h.bid('lamp', 'B', 300);
    expect(h.status('lamp').leader).toBe('A');
    expect(h.status('lamp').price).toBe(310);
    h.bid('lamp', 'B', 600);
    expect(h.status('lamp').leader).toBe('B');
    expect(h.status('lamp').price).toBe(510);
    h.bid('lamp', 'A', 600);
    expect(h.status('lamp').leader).toBe('B');
    expect(h.status('lamp').price).toBe(600);
  });

  it('status before any bid reports leader null, price null, open true and reserveMet false, with reserve 0', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    expect(h.status('a')).toEqual({ leader: null, price: null, open: true, reserveMet: false });
  });

  it('reserveMet is false below the reserve and true when the leader maximum equals the reserve', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10, 400);
    h.bid('a', 'A', 399);
    expect(h.status('a').reserveMet).toBe(false);
    h.bid('a', 'A', 400);
    expect(h.status('a').reserveMet).toBe(true);
  });

  it('status on an unknown item throws AuctionError', () => {
    const h = new AuctionHouse();
    expect(() => h.status('nope')).toThrow(AuctionError);
  });

  it('status after close keeps the final leader and price and reports open false', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.bid('a', 'A', 500);
    h.bid('a', 'B', 300);
    expect(h.close('a')).toEqual({ winner: 'A', price: 310 });
    expect(h.status('a')).toEqual({ leader: 'A', price: 310, open: false, reserveMet: true });
  });

  it('close with no bids returns winner null and price null and leaves the item closed', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    expect(h.close('a')).toEqual({ winner: null, price: null });
    expect(h.status('a').open).toBe(false);
  });

  it('close returns winner null and price null when the leader maximum is below the reserve', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10, 400);
    h.bid('a', 'A', 399);
    expect(h.close('a')).toEqual({ winner: null, price: null });
  });

  it('close pays max(price, reserve): with reserve 300, A 500 and B 350 close gives A at 360', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10, 300);
    h.bid('a', 'A', 500);
    h.bid('a', 'B', 350);
    expect(h.close('a')).toEqual({ winner: 'A', price: 360 });
  });

  it('close with the reserve above the price charges the reserve: reserve 300, single bid of exactly 300 closes at 300 for that bidder', () => {
    const h = new AuctionHouse();
    h.open('b', 100, 10, 300);
    h.bid('b', 'A', 300);
    expect(h.close('b')).toEqual({ winner: 'A', price: 300 });
  });

  it('closing an item twice throws AuctionError, and closing an unknown item throws AuctionError', () => {
    const h = new AuctionHouse();
    h.open('a', 100, 10);
    h.close('a');
    expect(() => h.close('a')).toThrow(AuctionError);
    expect(() => h.close('zz')).toThrow(AuctionError);
  });
});
