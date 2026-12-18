# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_retry_consumer.test.ts`, the acceptance suite the task owner approved before any code was written (ts97e21fab8104).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| başarısız bir mesaj kuyruktaki sonraki mesajların işlenmesini engellemez | passed |
| deneme sayısı consumer yeniden başlatılsa da mesajla birlikte saklanır: iki tüketici toplam maxAttempts kez çağırır | passed |
| handler ilk denemede başarılı olursa mesaj bir kez işlenir ve .failed kuyruğuna gitmez | passed |
| her zaman hata veren mesaj için handler tam maxAttempts kez çağrılır ve sonra tekrar çağrılmaz | passed |
| ilk denemede hata veren, ikincide başarılı olan mesaj .failed kuyruğuna gitmez | passed |
| maxAttempts deneme başarısız olunca mesaj gövdesi değişmeden .failed kuyruğuna taşınır ve tekrar denenmez | passed |
| maxAttempts. denemede başarılı olan mesaj .failed kuyruğuna gitmez ve handler o mesaj için tam maxAttempts kez çağrılır | passed |
| maxAttempts=1 ise hata veren mesaj tek denemeden sonra .failed kuyruğuna gider | passed |
| publish, gövdesi kalıcı (persistent) bir mesaj olarak kuyruğa gönderir | passed |
| publish, mesaj gövdesini hiç değiştirmeden gönderir | passed |
| start, `${queue}.failed` kuyruğunu kalıcı (durable) olarak oluşturur | passed |
| start, kuyruk boşken hemen çözülür ve sonradan gelen mesajı işler | passed |
| start, kuyruğu kalıcı (durable) olarak oluşturur | passed |
