# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_amqp_url.test.ts`, the acceptance suite the task owner approved before any code was written (tsa432aa5fcea5).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 19 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| parseAmqpUrl > %2Fprod vhost olarak /prod değerine çözülür | passed |
| parseAmqpUrl > a%40b kullanıcı adı a@b değerine çözülür | passed |
| parseAmqpUrl > amqp ve amqps dışındaki protokol http için hata fırlatır | passed |
| parseAmqpUrl > amqp ve amqps dışındaki protokol https için hata fırlatır | passed |
| parseAmqpUrl > amqp://app:s3cret@broker.local:5673/shop adresini protocol amqp, user app, password s3cret, host broker.l | passed |
| parseAmqpUrl > amqps:// adresinde protocol amqps olarak döner | passed |
| parseAmqpUrl > bağlantı kurmadan var olmayan bir sunucu adresini de ayrıştırır | passed |
| parseAmqpUrl > döndürülen nesne tam olarak protocol, user, password, host, port ve vhost alanlarını içerir | passed |
| parseAmqpUrl > fonksiyon senkrondur, bir Promise döndürmez | passed |
| parseAmqpUrl > kullanıcı ve parola yoksa user ve password ikisi de guest olur | passed |
| parseAmqpUrl > port verilmişse varsayılan port yerine verilen port kullanılır | passed |
| parseAmqpUrl > port yoksa amqp için port 5672 olur | passed |
| parseAmqpUrl > port yoksa amqps için port 5671 olur | passed |
| parseAmqpUrl > yalnız kullanıcı verilirse parola guest olur | passed |
| parseAmqpUrl > yalnız parola verilirse kullanıcı guest olur | passed |
| parseAmqpUrl > yol yalnız / ise vhost / | passed |
| parseAmqpUrl > yol yoksa vhost / olur | passed |
| parseAmqpUrl > yüzde kodlu parola çözülür | passed |
| parseAmqpUrl > çok segmentli yol vhost için tüm kalan yol olarak alınır (a/b) | passed |
