# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `ticket_route.test.ts`, the acceptance suite the task owner approved before any code was written (tsc12443a6b4fa).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 41 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| missingTickets > missingTickets: 10000 ayrı bilet (a_i->b_i) ile 9999 döner | passed |
| missingTickets > missingTickets: 20000 biletlik halka ile 0 döner | passed |
| missingTickets > missingTickets: A->A ve A->B ile 0 döner | passed |
| missingTickets > missingTickets: A->B iki kez ile 1 döner | passed |
| missingTickets > missingTickets: A->B, A->C ve ayrı X<->Y devresi ile 2 döner | passed |
| missingTickets > missingTickets: C->C öz döngüsü ile A->B birlikte 1 döner | passed |
| missingTickets > missingTickets: bilet yoksa 0 döner | passed |
| missingTickets > missingTickets: eklenen biletler yalnız biletlerde geçen şehirler arasında olabilir; A->B, A->C, X<->Y  | passed |
| missingTickets > missingTickets: iki ayrı dönüş devresi A<->B ve C<->D ile 1 döner | passed |
| missingTickets > missingTickets: tam rota zaten varsa (A->B, B->C) 0 döner | passed |
| missingTickets > missingTickets: tek bilet A->B ile 0 döner | passed |
| missingTickets > missingTickets: tek dönüş devresi A->B, B->A ile 0 döner | passed |
| missingTickets > missingTickets: tek öz döngü A->A ile 0 döner | passed |
| missingTickets > missingTickets: yalnız A->B ve C->D ile 1 döner | passed |
| missingTickets > missingTickets: üç ayrı bilet A->B, C->D, E->F ile 2 döner | passed |
| possibleStarts > possibleStarts: A->B, B->A, B->C, C->B ile [A,B,C] döner | passed |
| possibleStarts > possibleStarts: A->B, B->C, C->A devresinde [A,B,C] döner | passed |
| possibleStarts > possibleStarts: A->B, B->C, C->A, A->D ile yalnız [A] döner | passed |
| possibleStarts > possibleStarts: A->B, B->C, C->B ile yalnız [A] döner | passed |
| possibleStarts > possibleStarts: A->C, A->B, B->A ile yalnız [A] döner | passed |
| possibleStarts > possibleStarts: başlangıçlar < sırasına göre sıralanır: b->A, A->b ile [A,b] döner | passed |
| possibleStarts > possibleStarts: bilet yoksa [] döner | passed |
| possibleStarts > possibleStarts: iki ayrı dönüş devresi A<->B ve C<->D varsa tam rota yoktur, [] döner | passed |
| possibleStarts > possibleStarts: yalnız A->B ve C->D varsa [] döner | passed |
| possibleStarts > possibleStarts: yalnız öz döngü A->A ile [A] döner | passed |
| rebuild > rebuild: 20000 biletlik tek halka c0->c1->...->c0, c0 dan başlayınca 20001 elemanlı rota döner | passed |
| rebuild > rebuild: 20000 biletlik zincir c0->...->c20000, stack taşması olmadan tam rotayı döndürür | passed |
| rebuild > rebuild: A->B, A->C, C->A ve başlangıç A ise [A,C,A,B] döner; B yoluna önce gitmek çıkmaza sokar | passed |
| rebuild > rebuild: A->B, B->C, C->B ile başlangıç A ise [A,B,C,B] döner | passed |
| rebuild > rebuild: A->C, A->B, B->A ve başlangıç A ile rota [A,B,A,C] döner | passed |
| rebuild > rebuild: aynı bilet iki kez varsa her kopya ayrı kullanılır: A->B, A->B, B->A ile [A,B,A,B] döner | passed |
| rebuild > rebuild: başlangıç şehri hiçbir biletin çıkış noktası değilse null döner | passed |
| rebuild > rebuild: başlangıç, tam rotanın başladığı şehir değilse null döner (A->B, B->C ile start B) | passed |
| rebuild > rebuild: bilet tek yönlüdür; yalnız A->B ile B den başlayan tam rota yoktur, null döner | passed |
| rebuild > rebuild: bilet yoksa [start] döner | passed |
| rebuild > rebuild: döndürülen rota her bileti tam bir kez kullanır ve her adım önceki biletin bittiği yerden başlar | passed |
| rebuild > rebuild: girdi dizisi değiştirilmez (uzunluk ve sıra aynı kalır) | passed |
| rebuild > rebuild: yalnız A->B ve C->D varsa null döner | passed |
| rebuild > rebuild: yalnız öz döngü A->A ile [A,A] döner | passed |
| rebuild > rebuild: öz döngü A->A ve A->B ile başlangıç A ise [A,A,B] döner | passed |
| rebuild > rebuild: şehir sıralaması JavaScript < ile yapılır: A->a, A->B, B->A, a->A ile [A,B,A,a,A] döner | passed |
