# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_ledger_consumer.test.ts`, the acceptance suite the task owner approved before any code was written (ts53dcbb5824bd).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| LedgerConsumer > account metin olmayan (veya eksik) mesajlar atılır ve arkasındaki geçerli mesaj işlenir | passed |
| LedgerConsumer > amount 1 (en küçük pozitif tam sayı) kabul edilir ve bakiyeye eklenir | passed |
| LedgerConsumer > amount pozitif tam sayı olmayan (0, negatif, 1.5, metin, eksik) mesajlar atılır ve arkasındaki geçerli  | passed |
| LedgerConsumer > aynı messageId ile gelen ikinci mesaj gövdesi farklı olsa da bakiyeye etki etmez | passed |
| LedgerConsumer > bozuk JSON mesajı atılır ve arkasındaki geçerli mesaj işlenir | passed |
| LedgerConsumer > boş messageId ve boş account metin olarak geçerlidir ve işlenir | passed |
| LedgerConsumer > close dinlemeyi durdurur ve bağlantıları kapatır; sonra gelen mesaj işlenmez | passed |
| LedgerConsumer > her geçerli mesaj amount kadar hesabın bakiyesine ekler | passed |
| LedgerConsumer > iki tüketici aynı kuyruğu dinlerken her mesaj iki kez gelse de her messageId bir kez işlenir | passed |
| LedgerConsumer > init tabloları oluşturur ve bilinmeyen hesabın bakiyesi 0 döner | passed |
| LedgerConsumer > init tekrar çağrılınca mevcut bakiyeleri silmez | passed |
| LedgerConsumer > messageId metin olmayan mesajlar atılır ve arkasındaki geçerli mesaj işlenir | passed |
| LedgerConsumer > start, başlamadan önce kuyruğa girmiş geçerli mesajları bakiyeye işler | passed |
| LedgerConsumer > stop dinlemeyi durdurur; sonra gelen mesaj işlenmez ve kuyrukta kalır | passed |
| LedgerConsumer > veritabanı hatasında geçerli mesaj atılmaz, kuyruğa geri konur ve tablolar düzelince işlenir | passed |
| publishCredit > publishCredit kuyruğu kalıcı (durable) olarak oluşturur | passed |
| publishCredit > publishCredit mesajı JSON olarak kuyruğa gönderir | passed |
