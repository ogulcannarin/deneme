# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_user_store.test.ts`, the acceptance suite the task owner approved before any code was written (tsb2c16de334cc).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| UserStore > DuplicateEmailError, mesajı korunan bir Error alt sınıfıdır | passed |
| UserStore > aynı e-posta ikinci kez kaydedilirse register DuplicateEmailError ile reddedilir | passed |
| UserStore > aynı örnekte aynı e-postanın eş zamanlı kayıtlarından yalnız biri başarılı olur, diğeri DuplicateEmailError  | passed |
| UserStore > close bağlantıları kapatır ve undefined ile tamamlanır | passed |
| UserStore > dört farklı örnekten eş zamanlı aynı e-posta kaydında tam bir kayıt başarılı olur, diğerleri DuplicateEmailE | passed |
| UserStore > farklı UserStore örneklerinden eş zamanlı aynı e-posta kaydında yalnız biri başarılı olur | passed |
| UserStore > findByEmail büyük/küçük harf fark etmeksizin aynı kullanıcıyı bulur | passed |
| UserStore > findByEmail kayıtlı olmayan bir e-posta için undefined döner | passed |
| UserStore > harf büyüklüğü farklı aynı e-posta ikinci kez kaydedilirse DuplicateEmailError ile reddedilir | passed |
| UserStore > init aynı örnekte art arda çağrıldığında hata vermez | passed |
| UserStore > init farklı UserStore örnekleri tarafından sırayla aynı veritabanında çağrılabilir | passed |
| UserStore > init, PostgreSQL tablosunu yoksa oluşturur ve ardından kayıt yapılabilir | passed |
| UserStore > kaydedilen kullanıcı başka bir UserStore örneğinden de PostgreSQL üzerinden bulunur | passed |
| UserStore > reddedilen tekrar kayıt mevcut kaydı değiştirmez | passed |
| UserStore > register dönen id pozitif bir tam sayıdır | passed |
| UserStore > register e-postayı küçük harfe çevirerek ve adı verildiği gibi içeren { id, email, name } döndürür | passed |
| UserStore > register ile kaydedilen e-posta findByEmail ile küçük harfle bulunur ve küçük harfli e-posta döner | passed |
