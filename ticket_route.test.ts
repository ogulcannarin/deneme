import { describe, it, expect } from 'vitest';
import { rebuild, possibleStarts, missingTickets, Ticket } from './ticket_route';

function routePairs(route: string[]): string[] {
  const out: string[] = [];
  for (let i = 0; i + 1 < route.length; i++) out.push(route[i] + '>' + route[i + 1]);
  return out.sort();
}

function ticketPairs(tickets: Ticket[]): string[] {
  return tickets.map((t) => t[0] + '>' + t[1]).sort();
}

describe('rebuild', () => {
  it('rebuild: A->C, A->B, B->A ve başlangıç A ile rota [A,B,A,C] döner', () => {
    const t: Ticket[] = [['A', 'C'], ['A', 'B'], ['B', 'A']];
    expect(rebuild(t, 'A')).toEqual(['A', 'B', 'A', 'C']);
  });

  it('rebuild: A->B, A->C, C->A ve başlangıç A ise [A,C,A,B] döner; B yoluna önce gitmek çıkmaza sokar', () => {
    const t: Ticket[] = [['A', 'B'], ['A', 'C'], ['C', 'A']];
    expect(rebuild(t, 'A')).toEqual(['A', 'C', 'A', 'B']);
  });

  it('rebuild: yalnız A->B ve C->D varsa null döner', () => {
    const t: Ticket[] = [['A', 'B'], ['C', 'D']];
    expect(rebuild(t, 'A')).toBeNull();
  });

  it('rebuild: bilet yoksa [start] döner', () => {
    const t: Ticket[] = [];
    expect(rebuild(t, 'X')).toEqual(['X']);
  });

  it('rebuild: başlangıç şehri hiçbir biletin çıkış noktası değilse null döner', () => {
    const t: Ticket[] = [['A', 'B']];
    expect(rebuild(t, 'C')).toBeNull();
  });

  it('rebuild: bilet tek yönlüdür; yalnız A->B ile B den başlayan tam rota yoktur, null döner', () => {
    const t: Ticket[] = [['A', 'B']];
    expect(rebuild(t, 'B')).toBeNull();
  });

  it('rebuild: başlangıç, tam rotanın başladığı şehir değilse null döner (A->B, B->C ile start B)', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'C']];
    expect(rebuild(t, 'B')).toBeNull();
  });

  it('rebuild: aynı bilet iki kez varsa her kopya ayrı kullanılır: A->B, A->B, B->A ile [A,B,A,B] döner', () => {
    const t: Ticket[] = [['A', 'B'], ['A', 'B'], ['B', 'A']];
    expect(rebuild(t, 'A')).toEqual(['A', 'B', 'A', 'B']);
  });

  it('rebuild: öz döngü A->A ve A->B ile başlangıç A ise [A,A,B] döner', () => {
    const t: Ticket[] = [['A', 'A'], ['A', 'B']];
    expect(rebuild(t, 'A')).toEqual(['A', 'A', 'B']);
  });

  it('rebuild: yalnız öz döngü A->A ile [A,A] döner', () => {
    const t: Ticket[] = [['A', 'A']];
    expect(rebuild(t, 'A')).toEqual(['A', 'A']);
  });

  it('rebuild: şehir sıralaması JavaScript < ile yapılır: A->a, A->B, B->A, a->A ile [A,B,A,a,A] döner', () => {
    const t: Ticket[] = [['A', 'a'], ['A', 'B'], ['B', 'A'], ['a', 'A']];
    expect(rebuild(t, 'A')).toEqual(['A', 'B', 'A', 'a', 'A']);
  });

  it('rebuild: A->B, B->C, C->B ile başlangıç A ise [A,B,C,B] döner', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'C'], ['C', 'B']];
    expect(rebuild(t, 'A')).toEqual(['A', 'B', 'C', 'B']);
  });

  it('rebuild: döndürülen rota her bileti tam bir kez kullanır ve her adım önceki biletin bittiği yerden başlar', () => {
    const t: Ticket[] = [['A', 'C'], ['A', 'B'], ['B', 'A'], ['C', 'A'], ['A', 'A']];
    const route = rebuild(t, 'A') as string[];
    expect(route.length).toBe(t.length + 1);
    expect(route[0]).toBe('A');
    expect(routePairs(route)).toEqual(ticketPairs(t));
  });

  it('rebuild: girdi dizisi değiştirilmez (uzunluk ve sıra aynı kalır)', () => {
    const t: Ticket[] = [['A', 'C'], ['A', 'B'], ['B', 'A']];
    const snapshot = t.map((x) => [x[0], x[1]]);
    const route = rebuild(t, 'A');
    expect(route).toEqual(['A', 'B', 'A', 'C']);
    expect(t).toEqual(snapshot);
  });

  it('rebuild: 20000 biletlik tek halka c0->c1->...->c0, c0 dan başlayınca 20001 elemanlı rota döner', () => {
    const n = 20000;
    const t: Ticket[] = [];
    for (let i = 0; i < n; i++) t.push(['c' + i, 'c' + ((i + 1) % n)]);
    const expected: string[] = [];
    for (let i = 0; i <= n; i++) expected.push('c' + (i % n));
    expect(rebuild(t, 'c0')).toEqual(expected);
  });

  it('rebuild: 20000 biletlik zincir c0->...->c20000, stack taşması olmadan tam rotayı döndürür', () => {
    const n = 20000;
    const t: Ticket[] = [];
    for (let i = 0; i < n; i++) t.push(['c' + i, 'c' + (i + 1)]);
    const expected: string[] = [];
    for (let i = 0; i <= n; i++) expected.push('c' + i);
    expect(rebuild(t, 'c0')).toEqual(expected);
  });
});

describe('possibleStarts', () => {
  it('possibleStarts: A->C, A->B, B->A ile yalnız [A] döner', () => {
    const t: Ticket[] = [['A', 'C'], ['A', 'B'], ['B', 'A']];
    expect(possibleStarts(t)).toEqual(['A']);
  });

  it('possibleStarts: yalnız A->B ve C->D varsa [] döner', () => {
    const t: Ticket[] = [['A', 'B'], ['C', 'D']];
    expect(possibleStarts(t)).toEqual([]);
  });

  it('possibleStarts: bilet yoksa [] döner', () => {
    const t: Ticket[] = [];
    expect(possibleStarts(t)).toEqual([]);
  });

  it('possibleStarts: A->B, B->C, C->A devresinde [A,B,C] döner', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'C'], ['C', 'A']];
    expect(possibleStarts(t)).toEqual(['A', 'B', 'C']);
  });

  it('possibleStarts: başlangıçlar < sırasına göre sıralanır: b->A, A->b ile [A,b] döner', () => {
    const t: Ticket[] = [['b', 'A'], ['A', 'b']];
    expect(possibleStarts(t)).toEqual(['A', 'b']);
  });

  it('possibleStarts: A->B, B->C, C->B ile yalnız [A] döner', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'C'], ['C', 'B']];
    expect(possibleStarts(t)).toEqual(['A']);
  });

  it('possibleStarts: iki ayrı dönüş devresi A<->B ve C<->D varsa tam rota yoktur, [] döner', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'A'], ['C', 'D'], ['D', 'C']];
    expect(possibleStarts(t)).toEqual([]);
  });

  it('possibleStarts: yalnız öz döngü A->A ile [A] döner', () => {
    const t: Ticket[] = [['A', 'A']];
    expect(possibleStarts(t)).toEqual(['A']);
  });

  it('possibleStarts: A->B, B->A, B->C, C->B ile [A,B,C] döner', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'A'], ['B', 'C'], ['C', 'B']];
    expect(possibleStarts(t)).toEqual(['A', 'B', 'C']);
  });

  it('possibleStarts: A->B, B->C, C->A, A->D ile yalnız [A] döner', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'C'], ['C', 'A'], ['A', 'D']];
    expect(possibleStarts(t)).toEqual(['A']);
  });
});

describe('missingTickets', () => {
  it('missingTickets: yalnız A->B ve C->D ile 1 döner', () => {
    const t: Ticket[] = [['A', 'B'], ['C', 'D']];
    expect(missingTickets(t)).toBe(1);
  });

  it('missingTickets: bilet yoksa 0 döner', () => {
    const t: Ticket[] = [];
    expect(missingTickets(t)).toBe(0);
  });

  it('missingTickets: tam rota zaten varsa (A->B, B->C) 0 döner', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'C']];
    expect(missingTickets(t)).toBe(0);
  });

  it('missingTickets: tek dönüş devresi A->B, B->A ile 0 döner', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'A']];
    expect(missingTickets(t)).toBe(0);
  });

  it('missingTickets: iki ayrı dönüş devresi A<->B ve C<->D ile 1 döner', () => {
    const t: Ticket[] = [['A', 'B'], ['B', 'A'], ['C', 'D'], ['D', 'C']];
    expect(missingTickets(t)).toBe(1);
  });

  it('missingTickets: A->B, A->C ve ayrı X<->Y devresi ile 2 döner', () => {
    const t: Ticket[] = [['A', 'B'], ['A', 'C'], ['X', 'Y'], ['Y', 'X']];
    expect(missingTickets(t)).toBe(2);
  });

  it('missingTickets: eklenen biletler yalnız biletlerde geçen şehirler arasında olabilir; A->B, A->C, X<->Y ile 2 döner', () => {
    const t: Ticket[] = [['A', 'B'], ['A', 'C'], ['X', 'Y'], ['Y', 'X']];
    expect(missingTickets(t)).toBe(2);
  });

  it('missingTickets: tek öz döngü A->A ile 0 döner', () => {
    const t: Ticket[] = [['A', 'A']];
    expect(missingTickets(t)).toBe(0);
  });

  it('missingTickets: tek bilet A->B ile 0 döner', () => {
    const t: Ticket[] = [['A', 'B']];
    expect(missingTickets(t)).toBe(0);
  });

  it('missingTickets: üç ayrı bilet A->B, C->D, E->F ile 2 döner', () => {
    const t: Ticket[] = [['A', 'B'], ['C', 'D'], ['E', 'F']];
    expect(missingTickets(t)).toBe(2);
  });

  it('missingTickets: C->C öz döngüsü ile A->B birlikte 1 döner', () => {
    const t: Ticket[] = [['A', 'B'], ['C', 'C']];
    expect(missingTickets(t)).toBe(1);
  });

  it('missingTickets: A->B iki kez ile 1 döner', () => {
    const t: Ticket[] = [['A', 'B'], ['A', 'B']];
    expect(missingTickets(t)).toBe(1);
  });

  it('missingTickets: A->A ve A->B ile 0 döner', () => {
    const t: Ticket[] = [['A', 'A'], ['A', 'B']];
    expect(missingTickets(t)).toBe(0);
  });

  it('missingTickets: 10000 ayrı bilet (a_i->b_i) ile 9999 döner', () => {
    const t: Ticket[] = [];
    for (let i = 0; i < 10000; i++) t.push(['a' + i, 'b' + i]);
    expect(missingTickets(t)).toBe(9999);
  });

  it('missingTickets: 20000 biletlik halka ile 0 döner', () => {
    const n = 20000;
    const t: Ticket[] = [];
    for (let i = 0; i < n; i++) t.push(['c' + i, 'c' + ((i + 1) % n)]);
    expect(missingTickets(t)).toBe(0);
  });
});
