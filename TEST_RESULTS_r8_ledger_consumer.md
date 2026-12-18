# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_ledger_consumer.test.ts`, the acceptance suite the task owner approved before any code was written (ts0d2f9484af1a).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| bozuk mesajlar > JSON olmayan mesaj etki yapmadan atılır ve arkasındaki geçerli mesaj işlenir | passed |
| bozuk mesajlar > amount pozitif tam sayı olmayan mesajlar (0, negatif, 1.5, metin, null) etki yapmadan atılır ve sonraki | passed |
| bozuk mesajlar > boş metin messageId ve boş metin account geçerli sayılır ve bakiyeye eklenir | passed |
| bozuk mesajlar > messageId ya da account metin olmayan mesaj etki yapmadan atılır | passed |
| kuyruk tüketimi ve bakiye > amount tam olarak 1 olan geçerli mesaj bakiyeyi 1 artırır | passed |
| kuyruk tüketimi ve bakiye > bakiye PostgreSQL veritabanında saklanır: aynı URL ile yeni bir tüketici aynı bakiyeyi görür | passed |
| kuyruk tüketimi ve bakiye > balance bilinmeyen bir hesap için 0 döndürür | passed |
| kuyruk tüketimi ve bakiye > başlatılan tüketici kuyruğa gelen geçerli mesajı işler ve hesap bakiyesine ekler | passed |
| kuyruk tüketimi ve bakiye > birden fazla farklı messageId için her mesajın amount değeri hesap bakiyesine toplanır | passed |
| kuyruk tüketimi ve bakiye > init tabloları oluşturur: init sonrası bilinmeyen hesabın bakiyesi 0 döner ve init iki kez ç | passed |
| publishCredit, start, stop ve close > close dinlemeyi durdurur ve bütün bağlantıları kapatır; close sonucu tanımsızdır | passed |
| publishCredit, start, stop ve close > publishCredit kuyruğu kalıcı (durable) olarak oluşturur | passed |
| publishCredit, start, stop ve close > publishCredit mesajı JSON olarak kuyruğa gönderir | passed |
| publishCredit, start, stop ve close > stop çağrıldıktan sonra kuyruğa gelen mesaj işlenmez ve bakiye 0 kalır | passed |
| tekrar eden mesajlar > aynı kuyruğu iki tüketici dinlerken her mesaj iki kez gelse bile her messageId tam bir kez işleni | passed |
| tekrar eden mesajlar > aynı mesajın birebir tekrar gelmesi bakiyeyi ikinci kez artırmaz | passed |
| tekrar eden mesajlar > aynı messageId ile gelen ikinci mesaj gövdesi farklı olsa bile bakiyeyi değiştirmez | passed |
