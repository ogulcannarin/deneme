# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_user_store.test.ts`, the acceptance suite the task owner approved before any code was written (ts9682bbafe4d5).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| close > close() Promise<void> döndürür ve bağlantıları kapatır | passed |
| eşzamanlı kayıt > aynı e-posta aynı örnekte eşzamanlı kaydedilirse yalnız biri başarılı olur, diğerleri DuplicateEmailEr | passed |
| eşzamanlı kayıt > aynı e-posta farklı örneklerden eşzamanlı kaydedilirse yalnız biri başarılı olur, diğerleri DuplicateE | passed |
| init > Aynı veritabanında birden çok örnek init() işlemini sırayla hatasız çağırabilir | passed |
| init > init() Promise<void> döndürür, tabloyu oluşturur ve ardından register çalışır | passed |
| kalıcılık > kayıt kapatıldıktan sonra aynı veritabanını kullanan başka bir örnekte bulunur | passed |
| kayıt ve arama > findByEmail bilinmeyen bir e-posta için undefined döner | passed |
| kayıt ve arama > findByEmail harf büyüklüğünden bağımsız eşleşir ve kayıtlı kullanıcıyı { id, email, name } olarak döndü | passed |
| kayıt ve arama > iki farklı e-posta için register ayrı ve farklı id değerleri döndürür | passed |
| kayıt ve arama > register dönen id pozitif bir tam sayıdır | passed |
| kayıt ve arama > register e-postayı küçük harfe çevirip { id, email, name } döndürür | passed |
| tekrarlanan e-posta > DuplicateEmailError bir Error alt sınıfıdır ve name değeri DuplicateEmailError’dır | passed |
| tekrarlanan e-posta > aynı e-posta harf büyüklüğü farklı olarak tekrar kaydedilirse DuplicateEmailError ile reddedilir | passed |
| tekrarlanan e-posta > başka bir UserStore örneği aynı e-postayı tekrar kaydederse DuplicateEmailError alır | passed |
| tekrarlanan e-posta > reddedilen tekrar kaydı mevcut kaydı değiştirmez | passed |
