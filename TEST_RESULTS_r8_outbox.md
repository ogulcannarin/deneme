# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_outbox.test.ts`, the acceptance suite the task owner approved before any code was written (tse0bc06e8640d).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| close > close veritabani ve RabbitMQ baglantilarini kapatip undefined ile cozulur | passed |
| init > init tablolar zaten varken tekrar cagrilinca hata vermez | passed |
| init > init tablolari olusturur: init sonrasi placeOrder id dondurur ve pendingCount 1 artar | passed |
| pendingCount > pendingCount hic olay yokken 0 doner | passed |
| pendingCount > pendingCount yayinlanmamis olaylari sayar: iki siparisten sonra 2, relayOnce sonrasi 0 | passed |
| placeOrder > placeOrder RabbitMQ ya baglanmadan calisir: yanlis AMQP adresiyle siparis kabul edilir | passed |
| placeOrder > placeOrder siparis id sini sayi olarak dondurur ve iki siparisin id leri farklidir | passed |
| placeOrder > placeOrder siparisi ve olayi ayni islemde yazar: basarili cagri pendingCount degerini 1 artirir | passed |
| placeOrder > total 1 kabul edilir: pozitif tam sayinin alt siniri siparis olarak yazilir ve pendingCount 1 artar | passed |
| placeOrder > total pozitif tam sayi degilse placeOrder Error ile reddedilir ve olay yazilmaz: pendingCount ve relayOnce  | passed |
| relayOnce > RabbitMQ ya ulasilamazsa relayOnce reddedilir ve olaylar yayinlanmamis kalir | passed |
| relayOnce > baglanti hatasindan sonra basarili relayOnce bekleyen olaylari yayinlar | passed |
| relayOnce > ikinci relayOnce yeni olay yoksa 0 doner ve tekrar mesaj gondermez | passed |
| relayOnce > relayOnce her mesaji JSON {type:order.placed, orderId, customer, total} olarak gonderir | passed |
| relayOnce > relayOnce mesajlari kalici (persistent) gonderir ve kuyrugu durable olarak ilan eder | passed |
| relayOnce > relayOnce tum yayinlanmamis olaylari siparis sirasiyla yayinlar ve yayinlanan sayisini dondurur (queue argum | passed |
