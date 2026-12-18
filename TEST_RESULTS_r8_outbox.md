# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_outbox.test.ts`, the acceptance suite the task owner approved before any code was written (tsec5a9fc3563b).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 23 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| close > close çağrısı RabbitMQ kullanıldıktan sonra Promise<void> ile çözülür | passed |
| init > init orders ve events tablolarını oluşturur ve Promise<void> (undefined) döner | passed |
| init > init tablolar zaten varken tekrar çağrılınca hata vermez | passed |
| olay mesajı > olay mesajı kalıcı (deliveryMode 2) olarak gönderilir | passed |
| olay mesajı > olay mesajı tam olarak type, orderId, customer, total alanlarını taşır ve type order.placed dır | passed |
| olay mesajı > olay mesajındaki orderId, customer ve total siparişle eşleşir | passed |
| placeOrder > placeOrder RabbitMQ erişilemezken de başarılı olur | passed |
| placeOrder > placeOrder her sipariş için bir yayınlanmamış olay ekler | passed |
| placeOrder > placeOrder her yeni sipariş için farklı id döner | passed |
| placeOrder > placeOrder pozitif bir sayı olan sipariş id si döner | passed |
| placeOrder > reddedilen placeOrder ne olay ne sipariş bırakır: pendingCount değişmez | passed |
| placeOrder > total -1 RangeError ile reddedilir | passed |
| placeOrder > total 0 RangeError ile reddedilir | passed |
| placeOrder > total 1 kabul edilir | passed |
| placeOrder > total 1.5 RangeError ile reddedilir | passed |
| placeOrder > total NaN RangeError ile reddedilir | passed |
| relayOnce > RabbitMQ yanlış parolayla reddedilirse relayOnce hata ile reddedilir ve olaylar yayınlanmamış kalır | passed |
| relayOnce > başarısız relayOnce sonrası başarılı relayOnce kalan olayları yayınlar | passed |
| relayOnce > hiç olay yokken relayOnce 0 döner | passed |
| relayOnce > ikinci relayOnce yeni olay yoksa 0 döner ve mesaj göndermez | passed |
| relayOnce > relayOnce yayınladıktan sonra pendingCount 0 olur | passed |
| relayOnce > relayOnce yayınladığı olay sayısını döner | passed |
| relayOnce > relayOnce yayınlanmamış olayları sipariş sırasıyla yayınlar | passed |
