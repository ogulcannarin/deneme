import { describe, it, expect } from 'vitest';
import { maxFlow, upgradeGains, Pipe, FlowPlan } from './pipe_flow';

function p(from: string, to: string, capacity: number): Pipe {
  return { from, to, capacity };
}

function expectValidFlow(pipes: Pipe[], plan: FlowPlan, source: string, sink: string): void {
  expect(plan.flows.length).toBe(pipes.length);
  const net = new Map<string, number>();
  pipes.forEach((pipe, i) => {
    const f = plan.flows[i];
    expect(Number.isInteger(f)).toBe(true);
    expect(f >= 0 && f <= pipe.capacity).toBe(true);
    net.set(pipe.from, (net.get(pipe.from) ?? 0) - f);
    net.set(pipe.to, (net.get(pipe.to) ?? 0) + f);
  });
  net.forEach((value, node) => {
    if (node !== source && node !== sink) expect(value).toBe(0);
  });
  expect((net.get(source) ?? 0) + plan.total).toBe(0);
}

const example: Pipe[] = [p('S', 'A', 5), p('S', 'B', 3), p('A', 'T', 4), p('B', 'T', 6)];

it('the example S->A 5, S->B 3, A->T 4, B->T 6 with source S and sink T gives total 7', () => {
  const plan = maxFlow(example, 'S', 'T');
  expect(plan.total).toBe(7);
});

it('the example gives bottleneck [1, 2]', () => {
  expect(maxFlow(example, 'S', 'T').bottleneck).toEqual([1, 2]);
});

it('the example gives gains [0, 3, 1, 0]', () => {
  expect(upgradeGains(example, 'S', 'T')).toEqual([0, 3, 1, 0]);
});

it('every maxFlow result has whole-number flows within each capacity, conservation at points other than source and sink, and net outflow of the source equal to total', () => {
  expect(maxFlow(example, 'S', 'T').total).toBe(7);
  const parallel = [p('S', 'T', 2), p('S', 'T', 3)];
  const loops = [p('S', 'A', 4), p('A', 'B', 2), p('B', 'A', 2), p('B', 'T', 3)];
  const opposite = [p('S', 'A', 5), p('A', 'T', 3), p('T', 'A', 10)];
  expectValidFlow(example, maxFlow(example, 'S', 'T'), 'S', 'T');
  expectValidFlow(parallel, maxFlow(parallel, 'S', 'T'), 'S', 'T');
  expectValidFlow(loops, maxFlow(loops, 'S', 'T'), 'S', 'T');
  expectValidFlow(opposite, maxFlow(opposite, 'S', 'T'), 'S', 'T');
});

it('the example bottleneck pipes have capacities that sum to total 7', () => {
  const plan = maxFlow(example, 'S', 'T');
  const capSum = plan.bottleneck.reduce((acc, i) => acc + example[i].capacity, 0);
  expect(capSum).toBe(plan.total);
});

it('parallel pipes add up: S->T 2 and S->T 3 give total 5', () => {
  const pipes = [p('S', 'T', 2), p('S', 'T', 3)];
  const plan = maxFlow(pipes, 'S', 'T');
  expect(plan.total).toBe(5);
  expectValidFlow(pipes, plan, 'S', 'T');
});

it('a pipe in the opposite direction does not carry water backward: S->A 5, A->T 3, T->A 10 give total 3', () => {
  const pipes = [p('S', 'A', 5), p('A', 'T', 3), p('T', 'A', 10)];
  expect(maxFlow(pipes, 'S', 'T').total).toBe(3);
});

it('a pipe pointing toward the source is not usable: T->S 5 alone gives total 0', () => {
  expect(maxFlow([p('T', 'S', 5)], 'S', 'T').total).toBe(0);
});

it('loops do not stop the flow: S->A 4, A->B 2, B->A 2, B->T 3 give total 2 with a valid flow', () => {
  const pipes = [p('S', 'A', 4), p('A', 'B', 2), p('B', 'A', 2), p('B', 'T', 3)];
  const plan = maxFlow(pipes, 'S', 'T');
  expect(plan.total).toBe(2);
  expectValidFlow(pipes, plan, 'S', 'T');
});

it('a pipe from a point to itself is accepted: S->A 2, A->T 2, A->A 5 give total 2 with a valid flow', () => {
  const pipes = [p('S', 'A', 2), p('A', 'T', 2), p('A', 'A', 5)];
  const plan = maxFlow(pipes, 'S', 'T');
  expect(plan.total).toBe(2);
  expectValidFlow(pipes, plan, 'S', 'T');
});

it('maxFlow throws RangeError when source equals sink', () => {
  expect(() => maxFlow(example, 'S', 'S')).toThrow(RangeError);
});

it('upgradeGains throws RangeError when source equals sink', () => {
  expect(() => upgradeGains(example, 'S', 'S')).toThrow(RangeError);
});

it('maxFlow throws RangeError for a negative capacity', () => {
  expect(() => maxFlow([p('S', 'T', -1)], 'S', 'T')).toThrow(RangeError);
});

it('maxFlow throws RangeError for a capacity 1.5 that is not a whole number', () => {
  expect(() => maxFlow([p('S', 'T', 1.5)], 'S', 'T')).toThrow(RangeError);
});

it('maxFlow throws RangeError for capacity Infinity', () => {
  expect(() => maxFlow([p('S', 'T', Infinity)], 'S', 'T')).toThrow(RangeError);
});

it('maxFlow throws RangeError for capacity NaN', () => {
  expect(() => maxFlow([p('S', 'T', NaN)], 'S', 'T')).toThrow(RangeError);
});

it('upgradeGains throws RangeError for a negative capacity', () => {
  expect(() => upgradeGains([p('S', 'T', -1)], 'S', 'T')).toThrow(RangeError);
});

it('upgradeGains throws RangeError for a capacity 2.5 that is not a whole number', () => {
  expect(() => upgradeGains([p('S', 'T', 2.5)], 'S', 'T')).toThrow(RangeError);
});

it('capacity 0 is accepted: S->T 0 alone gives total 0 with flow 0 and no error', () => {
  const pipes = [p('S', 'T', 0)];
  const plan = maxFlow(pipes, 'S', 'T');
  expect(plan.total).toBe(0);
  expect(plan.flows).toEqual([0]);
});

it('capacity 1 is accepted: S->T 1 alone gives total 1', () => {
  expect(maxFlow([p('S', 'T', 1)], 'S', 'T').total).toBe(1);
});

it('capacities of 1000000000 are accepted: two parallel S->T pipes of 1000000000 give total 2000000000', () => {
  expect(maxFlow([p('S', 'T', 1000000000), p('S', 'T', 1000000000)], 'S', 'T').total).toBe(2000000000);
});

it('a source named by no pipe gives total 0, flows all 0, bottleneck [] and gains all 0', () => {
  const plan = maxFlow(example, 'X', 'T');
  expect(plan.total).toBe(0);
  expect(plan.flows).toEqual([0, 0, 0, 0]);
  expect(plan.bottleneck).toEqual([]);
  expect(upgradeGains(example, 'X', 'T')).toEqual([0, 0, 0, 0]);
});

it('a sink named by no pipe gives total 0, flows all 0, bottleneck [] and gains all 0', () => {
  const plan = maxFlow(example, 'S', 'X');
  expect(plan.total).toBe(0);
  expect(plan.flows).toEqual([0, 0, 0, 0]);
  expect(plan.bottleneck).toEqual([]);
  expect(upgradeGains(example, 'S', 'X')).toEqual([0, 0, 0, 0]);
});

it('when the sink cannot be reached (S->A 3, B->T 2) total is 0 and bottleneck is []', () => {
  const pipes = [p('S', 'A', 3), p('B', 'T', 2)];
  const plan = maxFlow(pipes, 'S', 'T');
  expect(plan.total).toBe(0);
  expect(plan.bottleneck).toEqual([]);
});

it('a zero-capacity pipe carries 0 and is not in the bottleneck: S->A 0, S->T 4 give bottleneck [1] and total 4', () => {
  const pipes = [p('S', 'A', 0), p('S', 'T', 4)];
  const plan = maxFlow(pipes, 'S', 'T');
  expect(plan.total).toBe(4);
  expect(plan.flows[0]).toBe(0);
  expect(plan.bottleneck).toEqual([1]);
});

it('two disjoint paths S->A 5, A->T 5, S->B 5, B->T 5 give total 10 and bottleneck [0, 2]', () => {
  const pipes = [p('S', 'A', 5), p('A', 'T', 5), p('S', 'B', 5), p('B', 'T', 5)];
  const plan = maxFlow(pipes, 'S', 'T');
  expect(plan.total).toBe(10);
  expect(plan.bottleneck).toEqual([0, 2]);
});

it('a bottleneck at the sink side: S->A 10, A->T 4 give total 4 and bottleneck [1]', () => {
  const pipes = [p('S', 'A', 10), p('A', 'T', 4)];
  const plan = maxFlow(pipes, 'S', 'T');
  expect(plan.total).toBe(4);
  expect(plan.bottleneck).toEqual([1]);
});

it('maxFlow does not change the pipes array or its pipe objects', () => {
  const pipes = [p('S', 'A', 5), p('A', 'T', 4)];
  const before = JSON.stringify(pipes);
  const refs = pipes.slice();
  expect(maxFlow(pipes, 'S', 'T').total).toBe(4);
  expect(JSON.stringify(pipes)).toBe(before);
  expect(pipes[0]).toBe(refs[0]);
  expect(pipes[1]).toBe(refs[1]);
});

it('upgradeGains does not change the pipes array or its pipe objects', () => {
  const pipes = [p('S', 'A', 5), p('A', 'T', 4)];
  const before = JSON.stringify(pipes);
  const refs = pipes.slice();
  expect(upgradeGains(pipes, 'S', 'T')).toEqual([0, 1]);
  expect(JSON.stringify(pipes)).toBe(before);
  expect(pipes[0]).toBe(refs[0]);
  expect(pipes[1]).toBe(refs[1]);
});

it('200 pipes with capacities near a billion are solved exactly: total 99999995050', () => {
  const big: Pipe[] = [];
  for (let i = 0; i < 100; i++) {
    big.push(p('S', 'M' + i, 1000000000 - i));
    big.push(p('M' + i, 'T', 1000000000));
  }
  expect(big.length).toBe(200);
  expect(maxFlow(big, 'S', 'T').total).toBe(100000000000 - 4950);
});

it('upgrading the only pipe S->T 5 makes the flow unlimited: gains [Infinity]', () => {
  expect(upgradeGains([p('S', 'T', 5)], 'S', 'T')).toEqual([Infinity]);
});

it('upgrading either of two parallel pipes S->T 2 and S->T 3 makes the flow unlimited: gains [Infinity, Infinity]', () => {
  expect(upgradeGains([p('S', 'T', 2), p('S', 'T', 3)], 'S', 'T')).toEqual([Infinity, Infinity]);
});

it('the chain S->A 3, A->T 5 gives gains [2, 0]', () => {
  expect(upgradeGains([p('S', 'A', 3), p('A', 'T', 5)], 'S', 'T')).toEqual([2, 0]);
});

it('a pipe in a part of the network unconnected to source and sink has gain 0: the example plus X->Y 4 gives gains [0, 3, 1, 0, 0]', () => {
  const pipes = [...example, p('X', 'Y', 4)];
  expect(upgradeGains(pipes, 'S', 'T')).toEqual([0, 3, 1, 0, 0]);
});

it('a self-loop pipe has gain 0: S->A 2, A->T 2, A->A 5 give gains [0, 0, 0]', () => {
  expect(upgradeGains([p('S', 'A', 2), p('A', 'T', 2), p('A', 'A', 5)], 'S', 'T')).toEqual([0, 0, 0]);
});
