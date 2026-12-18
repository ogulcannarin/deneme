# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_amqp_url.test.ts`, the acceptance suite the task owner approved before any code was written (ts3b735e28b2cc).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| parseAmqpUrl > amqp ve amqps dışındaki http protokolü Error fırlatır | passed |
| parseAmqpUrl > amqp ve amqps dışındaki https protokolü Error fırlatır | passed |
| parseAmqpUrl > amqps adresinde protocol alanı amqps döner | passed |
| parseAmqpUrl > açık port değeri olduğu gibi kullanılır (amqps://h:5680 için 5680) | passed |
| parseAmqpUrl > fonksiyon bağlantı kurmadan, ulaşılamayan bir host ile de nesne döner | passed |
| parseAmqpUrl > host alanı adreste yazıldığı gibi döner | passed |
| parseAmqpUrl > kullanıcı ve parola yoksa ikisi de guest olur | passed |
| parseAmqpUrl > kullanıcı yüzde kodlamasından çözülür: a%40b, a@b olur | passed |
| parseAmqpUrl > parola yüzde kodlamasından çözülür: p%3Aw, p:w olur | passed |
| parseAmqpUrl > port yoksa amqp için 5672 kullanılır | passed |
| parseAmqpUrl > port yoksa amqps için 5671 kullanılır | passed |
| parseAmqpUrl > vhost yüzde kodlamasından çözülür: %2Fprod, /prod olur | passed |
| parseAmqpUrl > vhost yüzde kodlamasından çözülür: a%40b, a@b olur | passed |
| parseAmqpUrl > yalnız kullanıcı verilirse kullanıcı korunur ve parola guest olur | passed |
| parseAmqpUrl > yol yalnız / ise vhost / olur | passed |
| parseAmqpUrl > yol yoksa vhost / olur | passed |
| parseAmqpUrl > örnek adresi tüm parçalarına ayırır | passed |
