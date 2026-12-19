# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `priority_tasks.test.ts`, the acceptance suite the task owner approved before any code was written (tsd4b7fe641a7d).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| PriorityTasks > add mesaj onaylandiktan sonra doner: ayni kuyruktaki baska ornek hemen gorur | passed |
| PriorityTasks > alinmis is bitirilene kadar baska orneğe verilmez | passed |
| PriorityTasks > ardisik retry islerinde attempt 2 ve 3 raporlanir | passed |
| PriorityTasks > bekleyen is yokken take hemen null doner | passed |
| PriorityTasks > bos metin ve Unicode metin oldugu gibi geri gelir | passed |
| PriorityTasks > close alinmis bitirilmemis isi kaybettirmez: yeni ornek ayni text, priority ve attempt ile alir | passed |
| PriorityTasks > done ikinci kez cagrilinca Error firlatilir | passed |
| PriorityTasks > done isi kalici olarak kaldirir: sonraki take sadece kalan isi verir | passed |
| PriorityTasks > done, retry sonrasinda cagrilinca Error firlatilir | passed |
| PriorityTasks > esit oncelikte once eklenen is once verilir | passed |
| PriorityTasks > iki ornek ayni kuyrugu paylasir: biri ekledigi isi digeri alir | passed |
| PriorityTasks > ilk take edilen isin attempt degeri 1, text ve priority eklendigi gibidir | passed |
| PriorityTasks > init sonrasi kuyruk bos hazir: bekleyen is yok ve failed kuyrugu bos | passed |
| PriorityTasks > ornek: a(1), b(5), c(5) eklenince take sirasi b, c, a | passed |
| PriorityTasks > priority -1, 10 ve 1.5 RangeError firlatir ve is eklenmez | passed |
| PriorityTasks > priority 0 ve 9 kabul edilir ve ikisi de bekleyen is sayisini artirir | passed |
| PriorityTasks > retry ikinci kez cagrilinca Error firlatilir ve is yalnizca bir kez eklenir | passed |
| PriorityTasks > retry isi ayni onceligin arkasina ekler | passed |
| PriorityTasks > retry onceligi 1 dusurur, attempt 1 artirir ve queued doner | passed |
| PriorityTasks > retry oncelik 0 olan isi 0 onceliginde tutar ve attempt artirir | passed |
| PriorityTasks > retry sonrasi close: yeniden alinan is dusurulmus oncelik ve artmis attempt ile gelir | passed |
| PriorityTasks > retry, done sonrasinda cagrilinca Error firlatilir ve is yeniden eklenmez | passed |
| PriorityTasks > takeFailed en eski metni once verir, kuyruk bosalinca null | passed |
| PriorityTasks > takeFailed, failed kuyrugu bosken null doner | passed |
| PriorityTasks > ucuncu denemede retry failed doner; is kuyrukta kalmaz ve metni failed kuyruguna gider | passed |
| PriorityTasks > waiting yalnizca alinmamis isleri sayar | passed |
| PriorityTasks > yuksek oncelik once verilir: 9 olan is 0 olan isten once gelir | passed |
