# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `queue_numbers.test.ts`, the acceptance suite the task owner approved before any code was written (ts584b4e18d41b).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| sıramatik > Aynı türdeki biletler alındıkları sırayla (FIFO) çağrılır | passed |
| sıramatik > Bir gişeye yeni çağrı yapılınca serving o yeni numarayı gösterir | passed |
| sıramatik > Boş kuyrukta yapılan call null döner ve serving önceki değerini korur | passed |
| sıramatik > Boş kuyrukta yapılan call waiting değerini değiştirmez | passed |
| sıramatik > Gişeye hiç numara çağrılmadıysa boş call sonrası serving null kalır | passed |
| sıramatik > Her başarılı call waiting değerini bir azaltır | passed |
| sıramatik > Her gişenin serving değeri diğer gişelerden bağımsızdır | passed |
| sıramatik > Hiç çağrı yapılmamış gişede serving null döner | passed |
| sıramatik > Karışık alımda öncelikli ve sıradan biletler ayrı ayrı FIFO sırayla çağrılır | passed |
| sıramatik > Kimse beklemiyorken call(desk) null döner | passed |
| sıramatik > Kuyruk boşaldıktan sonra alınan yeni bilet numarası artmaya devam eder | passed |
| sıramatik > Yeni QueueNumbers örneği hiç bilet alınmamış olarak başlar | passed |
| sıramatik > call(desk) sıradaki kişinin bilet numarasını döner | passed |
| sıramatik > serving(desk) o gişeye en son çağrılan numarayı döner | passed |
| sıramatik > take() argümansız çağrıldığında sıradan bilet verir | passed |
| sıramatik > take(false) sıradan bilet verir | passed |
| sıramatik > take(true) ve take() aynı sıradan numara alır | passed |
| sıramatik > waiting başlangıçta 0 döner | passed |
| sıramatik > waiting öncelikli ve sıradan bekleyenleri birlikte sayar | passed |
| sıramatik > Öncelikli biletler de kendi arasında alındıkları sırayla çağrılır | passed |
| sıramatik > Öncelikli biletler, alındıkları sıradan bağımsız olarak önce çağrılır | passed |
| sıramatik > İlk bilet numarası 1 dir ve her alınan bilette bir artar | passed |
