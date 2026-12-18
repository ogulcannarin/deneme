# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_memory_queue.test.ts`, the acceptance suite the task owner approved before any code was written (tsc5b97433a50c).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| ack > ack edilen mesaj kuyruktan kalıcı olarak kaldırılır | passed |
| ack > bilinmeyen bir tag ile ack Error fırlatır | passed |
| ack > nack ile geri konan mesajın tagi, yeniden teslim edilmeden ack edilemez: Error fırlatır | passed |
| ack > teslim edilmiş iki mesajdan biri ack edilirse diğeri hâlâ onaylanmayı bekler | passed |
| ack > zaten onaylanmış bir tag ile ack tekrar Error fırlatır | passed |
| nack > bir mesaj birden çok kez nack(true) edilse de her teslimde redelivered true ve aynı tag kalır | passed |
| nack > birden çok mesajdan biri nack(true) edilince önüne geçer ve sonraki mesaj sırada kalır | passed |
| nack > nack(tag, false) ile atılan mesaj tekrar teslim edilmez | passed |
| nack > nack(tag, false) mesajı atar; sonraki mesajlar sırayla gelir | passed |
| nack > nack(tag, true) ile geri konan mesaj size içinde bekleyen olarak sayılır | passed |
| nack > nack(tag, true) mesajı bekleyenlerin en önüne koyar | passed |
| nack > yeniden teslim edilen mesaj ack edilince kalıcı olarak kaldırılır | passed |
| nack > yeniden teslim edilen mesaj ilk teslimdeki tagi korur | passed |
| nack > yeniden teslim edilen mesaj redelivered true ile gelir | passed |
| publish ve get > bekleyen mesaj yoksa get undefined döner | passed |
| publish ve get > farklı mesajların tagleri birbirinden farklıdır | passed |
| publish ve get > get mesajları ilk giren ilk çıkar sırasıyla teslim eder | passed |
| publish ve get > publish edilen mesaj get ile gövdesi aynen ve redelivered false olarak teslim edilir | passed |
| publish ve get > publish geri dönüş değeri undefined'dır | passed |
| publish ve get > teslim edilen mesaj onaylanmadan tekrar get ile teslim edilmez | passed |
| size > ack size değerini değiştirmez | passed |
| size > boş kuyrukta size 0 döner | passed |
| size > size yalnız bekleyen mesajları sayar | passed |
| size > teslim edilip onaylanmamış mesaj size içinde sayılmaz | passed |
