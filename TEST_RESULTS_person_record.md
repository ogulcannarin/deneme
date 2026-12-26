# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `person_record.test.ts`, the acceptance suite the task owner approved before any code was written (ts5c94ecff0300).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 48 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Person > Person 6 veya 16 rakamlı ya da rakam dışı karakter içeren telefonla RangeError fırlatır | passed |
| Person > Person boş, yalnız boşluklu, '|' içeren veya satır sonu içeren adla RangeError fırlatır | passed |
| Person > Person id 0, -1 veya 1.5 ile RangeError fırlatır | passed |
| Person > Person id 1 ile kabul edilir | passed |
| Person > Person kurucusu id, name, phone alanlarını verilen değerlerle tutar | passed |
| Person > Person tek karakterli 'A' adıyla kabul edilir | passed |
| Person > Person telefonu '+' olmadan veya '+' ile birlikte 7 ve 15 rakamlı olduğunda kabul eder | passed |
| PersonRepo > Boş PersonRepo.dump '' döndürür | passed |
| PersonRepo > NotFoundError, Error'dan türeyen dışa aktarılmış bir sınıftır | passed |
| PersonRepo > PersonRepo.add aynı id'li ikinci kayıtta RangeError fırlatır | passed |
| PersonRepo > PersonRepo.add kaydı saklar ve get ile geri verir | passed |
| PersonRepo > PersonRepo.all kayıtları id sırasıyla döndürür | passed |
| PersonRepo > PersonRepo.dump satırları id|name|phone biçiminde, id sırasıyla, 
 ile birleştirir ve sonda satır sonu koym | passed |
| PersonRepo > PersonRepo.get olmayan id için NotFoundError fırlatır | passed |
| PersonRepo > PersonRepo.load '' ile boş depo verir | passed |
| PersonRepo > PersonRepo.load 3 alanı olmayan satırda RangeError fırlatır | passed |
| PersonRepo > PersonRepo.load dump çıktısını geri okur | passed |
| PersonRepo > PersonRepo.load geçersiz kayıtta (boş ad) RangeError fırlatır | passed |
| PersonRepo > PersonRepo.load sonunda satır sonu olan metni RangeError ile reddeder | passed |
| PersonRepo > PersonRepo.load tam sayı olmayan id'de RangeError fırlatır | passed |
| PersonRepo > PersonRepo.load tekrar eden id'de RangeError fırlatır | passed |
| PersonRepo > PersonRepo.remove kaydı siler | passed |
| PersonRepo > PersonRepo.remove olmayan id için NotFoundError fırlatır | passed |
| PersonRepo > PersonRepo.update aynı id'li kaydı yeni değerlerle değiştirir | passed |
| PersonRepo > PersonRepo.update olmayan id için NotFoundError fırlatır | passed |
| PersonService > PersonService, kurucuya verilen depoyu herkese açık repo alanında tutar | passed |
| PersonService > PersonService.exportText PersonRepo.dump ile aynı metni döndürür | passed |
| PersonService > PersonService.importText depoyu metindeki kayıtlarla değiştirir | passed |
| PersonService > PersonService.importText geçersiz metinde RangeError fırlatır ve depoyu değiştirmez | passed |
| PersonService > PersonService.register adı verildiği gibi, baştaki boşluklar dahil saklar | passed |
| PersonService > PersonService.register boş depoda id 1 verir | passed |
| PersonService > PersonService.register kayıtlı telefonla RangeError fırlatır | passed |
| PersonService > PersonService.register yeni id'yi en büyük id + 1 yapar ve kaydı depoya ekler | passed |
| PersonService > PersonService.remove id'li kişiyi siler; sonra repo.get NotFoundError fırlatır | passed |
| PersonService > PersonService.remove olmayan id için NotFoundError fırlatır | passed |
| PersonService > PersonService.remove silinen kişiyi arama sonuçlarından çıkarır | passed |
| PersonService > PersonService.remove yalnız verilen id'li kişiyi siler, diğer kişiler kalır | passed |
| PersonService > PersonService.rename adı değiştirir ve güncel kişiyi döndürür | passed |
| PersonService > PersonService.rename geçersiz adla RangeError fırlatır | passed |
| PersonService > PersonService.rename olmayan id için NotFoundError fırlatır | passed |
| PersonService > PersonService.search Latin harfli büyük/küçük harf farkını (Élif/él) yok sayar | passed |
| PersonService > PersonService.search ad veya telefonla eşleşen kişileri ada, eşitlikte id'ye göre sıralar | passed |
| PersonService > PersonService.search boş ön ek ile tüm kişileri ada ve id'ye göre döndürür | passed |
| PersonService > PersonService.search hem adı hem telefonu eşleşen kişiyi sonuçta bir kez döndürür | passed |
| PersonService > PersonService.search sonuçları ada, eşitlikte id'ye göre sıralar | passed |
| PersonService > PersonService.search telefon ön ekiyle eşleşen kişiyi döndürür | passed |
| PersonService > PersonService.search telefon önekini harfi harfine karşılaştırır; "905" ile "+905..." telefonu eşleşmez | passed |
| PersonService > PersonService.search ön ek ile başlayan adları büyük/küçük harf duyarsız bulur | passed |
