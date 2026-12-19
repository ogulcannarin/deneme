# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `pipe_flow.test.ts`, the acceptance suite the task owner approved before any code was written (ts9d009fcd0fac).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 35 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| 200 pipes with capacities near a billion are solved exactly: total 99999995050 | passed |
| a bottleneck at the sink side: S->A 10, A->T 4 give total 4 and bottleneck [1] | passed |
| a pipe from a point to itself is accepted: S->A 2, A->T 2, A->A 5 give total 2 with a valid flow | passed |
| a pipe in a part of the network unconnected to source and sink has gain 0: the example plus X->Y 4 gives gains [0, 3, 1, | passed |
| a pipe in the opposite direction does not carry water backward: S->A 5, A->T 3, T->A 10 give total 3 | passed |
| a pipe pointing toward the source is not usable: T->S 5 alone gives total 0 | passed |
| a self-loop pipe has gain 0: S->A 2, A->T 2, A->A 5 give gains [0, 0, 0] | passed |
| a sink named by no pipe gives total 0, flows all 0, bottleneck [] and gains all 0 | passed |
| a source named by no pipe gives total 0, flows all 0, bottleneck [] and gains all 0 | passed |
| a zero-capacity pipe carries 0 and is not in the bottleneck: S->A 0, S->T 4 give bottleneck [1] and total 4 | passed |
| capacities of 1000000000 are accepted: two parallel S->T pipes of 1000000000 give total 2000000000 | passed |
| capacity 0 is accepted: S->T 0 alone gives total 0 with flow 0 and no error | passed |
| capacity 1 is accepted: S->T 1 alone gives total 1 | passed |
| every maxFlow result has whole-number flows within each capacity, conservation at points other than source and sink, and | passed |
| loops do not stop the flow: S->A 4, A->B 2, B->A 2, B->T 3 give total 2 with a valid flow | passed |
| maxFlow does not change the pipes array or its pipe objects | passed |
| maxFlow throws RangeError for a capacity 1.5 that is not a whole number | passed |
| maxFlow throws RangeError for a negative capacity | passed |
| maxFlow throws RangeError for capacity Infinity | passed |
| maxFlow throws RangeError for capacity NaN | passed |
| maxFlow throws RangeError when source equals sink | passed |
| parallel pipes add up: S->T 2 and S->T 3 give total 5 | passed |
| the chain S->A 3, A->T 5 gives gains [2, 0] | passed |
| the example S->A 5, S->B 3, A->T 4, B->T 6 with source S and sink T gives total 7 | passed |
| the example bottleneck pipes have capacities that sum to total 7 | passed |
| the example gives bottleneck [1, 2] | passed |
| the example gives gains [0, 3, 1, 0] | passed |
| two disjoint paths S->A 5, A->T 5, S->B 5, B->T 5 give total 10 and bottleneck [0, 2] | passed |
| upgradeGains does not change the pipes array or its pipe objects | passed |
| upgradeGains throws RangeError for a capacity 2.5 that is not a whole number | passed |
| upgradeGains throws RangeError for a negative capacity | passed |
| upgradeGains throws RangeError when source equals sink | passed |
| upgrading either of two parallel pipes S->T 2 and S->T 3 makes the flow unlimited: gains [Infinity, Infinity] | passed |
| upgrading the only pipe S->T 5 makes the flow unlimited: gains [Infinity] | passed |
| when the sink cannot be reached (S->A 3, B->T 2) total is 0 and bottleneck is [] | passed |
