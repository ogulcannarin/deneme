# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_retry_consumer.test.ts`, the acceptance suite the task owner approved before any code was written (tsba383aa04ac5).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 12 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| publish > publish gövdeyi değiştirmeden gönderir; tüketici aynı metni alır | passed |
| publish > publish mesajı kalıcı (deliveryMode 2) olarak gönderir | passed |
| publish > publish çözüldüğünde mesaj kuyrukta görünür durumdadır (broker onayından sonra) | passed |
| start ve tüketim > başarısız mesaj diğer mesajların işlenmesini engellemez | passed |
| start ve tüketim > başarıyla işlenen mesaj handler tarafından bir kez alınır ve .failed kuyruğuna gitmez | passed |
| start ve tüketim > deneme sayısı yeniden başlatmadan sonra da korunur: başarısız denemeler mesaj başlıklarında tutulur v | passed |
| start ve tüketim > handler her zaman hata verirse mesaj tam maxAttempts (3) kez çağrılır | passed |
| start ve tüketim > maxAttempts 1 iken başarısız mesaj bir kez çağrılır ve .failed kuyruğuna gider | passed |
| start ve tüketim > maxAttempts tükendikten sonra mesaj gövdesi değişmeden .failed kuyruğuna taşınır ve kuyrukta kalmaz | passed |
| start ve tüketim > start, kuyruğu ve `<kuyruk>.failed` kuyruğunu kalıcı olarak oluşturur; ikisi de başlangıçta boştur | passed |
| start ve tüketim > stop, başlatılmış bir tüketiciyi durdurur ve Promise<void> olarak çözülür | passed |
| start ve tüketim > üçüncü denemede başarılı olan mesaj .failed kuyruğuna gitmez ve ana kuyrukta kalmaz | passed |
