# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_memory_queue.test.ts`, the acceptance suite the task owner approved before any code was written (tsb81f595fec9f).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| MemoryQueue > ack bilinmeyen bir tag ile Error fırlatır | passed |
| MemoryQueue > ack bir mesajı kaldırır, diğer teslim edilmiş mesaj etkilenmez | passed |
| MemoryQueue > ack sonrası mesaj kalıcı olarak kaldırılır: size değişmez ve get undefined döner | passed |
| MemoryQueue > aynı tag ikinci kez ack edilirse Error fırlatır | passed |
| MemoryQueue > bekleyen mesaj yokken get undefined döner | passed |
| MemoryQueue > birden çok requeue da son requeue edilen mesaj en önce gelir | passed |
| MemoryQueue > boş gövdeli mesaj boş string olarak teslim edilir | passed |
| MemoryQueue > get ilk giren ilk çıkar sırasıyla teslim eder | passed |
| MemoryQueue > get teslim edilen nesnede tag sayı, body string, redelivered boolean alanları sağlar | passed |
| MemoryQueue > ilk teslimde redelivered false döner | passed |
| MemoryQueue > nack(tag, false) mesajı atar ve tekrar teslim edilmez | passed |
| MemoryQueue > nack(tag, true) mesajı kuyruğun önüne koyar | passed |
| MemoryQueue > publish edilen mesaj get ile gövdesiyle teslim edilir | passed |
| MemoryQueue > requeue edilen mesajın sonraki teslimi redelivered true döner | passed |
| MemoryQueue > requeue sonrası size bekleyen mesajları sayar | passed |
| MemoryQueue > size yalnız bekleyen mesajları sayar | passed |
| MemoryQueue > tag değerleri her mesaj için farklıdır | passed |
| MemoryQueue > teslim edilmiş mesaj onaylanana kadar tekrar get ile verilmez | passed |
| MemoryQueue > tüm mesajlar teslim edilince get undefined döner | passed |
| MemoryQueue > yeni kuyrukta size 0 döner | passed |
