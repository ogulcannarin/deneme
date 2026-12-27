# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `lesson_record.test.ts`, the acceptance suite the task owner approved before any code was written (ts9bcf21825cc7).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 72 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Lesson > başlık boş değilse kabul edilir | passed |
| Lesson > başlık boş string ise RangeError fırlatır | passed |
| Lesson > geçerli kod, başlık ve koltuk sayısı alanlarda aynen tutulur | passed |
| Lesson > kod tam üç büyük harf ve üç rakamdan oluşuyorsa kabul edilir | passed |
| Lesson > kod üç büyük harf ve üç rakam değilse RangeError fırlatır | passed |
| Lesson > koltuk sayısı 0 veya negatifse RangeError fırlatır | passed |
| Lesson > koltuk sayısı tam olarak 1 kabul edilir | passed |
| Lesson > koltuk sayısı tam sayı değilse RangeError fırlatır | passed |
| LessonRepo > NotFoundError bir Error alt sınıfıdır | passed |
| LessonRepo > add aynı kodlu ikinci dersi RangeError ile reddeder | passed |
| LessonRepo > boş depo için snapshot yalnız boş lessons listesi içeren JSON döndürür | passed |
| LessonRepo > codes tüm kodları sıralı döndürür | passed |
| LessonRepo > get kayıtlı dersi kodu ve alanlarıyla döndürür | passed |
| LessonRepo > get kayıtlı olmayan kod için NotFoundError fırlatır | passed |
| LessonRepo > restore JSON değilse RangeError fırlatır | passed |
| LessonRepo > restore alan sırası farklı girdiyi kabul edip snapshot ile kanonik biçimde yazar | passed |
| LessonRepo > restore aynı kodu iki kez içeren metni RangeError ile reddeder | passed |
| LessonRepo > restore boş ders listesini kabul eder | passed |
| LessonRepo > restore geçersiz ders içeren metni RangeError ile reddeder | passed |
| LessonRepo > restore snapshot çıktısını aynı derslerle yeni bir depo olarak geri yükler | passed |
| LessonRepo > restore yapısı yanlış metinleri RangeError ile reddeder | passed |
| LessonRepo > setStudents kural denetlemez: koltuktan fazla öğrenciyi saklar | passed |
| LessonRepo > setStudents öğrenci listesini verilen listeyle değiştirir | passed |
| LessonRepo > snapshot dersleri koda göre sıralar ve alan sırası code, seats, students, title olur | passed |
| LessonRepo > students kayıtlı öğrencileri sıralı döndürür | passed |
| LessonRepo > students ve setStudents kayıtlı olmayan ders için NotFoundError fırlatır | passed |
| LessonRepo > students yeni dersin boş listesini döndürür | passed |
| LessonRepo > yeni depo boş ve codes boş dizi döndürür | passed |
| LessonService > constructor repo alanını public olarak tutar | passed |
| LessonService > drop kayıtlı olmayan öğrenci için RangeError fırlatır | passed |
| LessonService > drop kayıtlı öğrenciyi dersten çıkarır | passed |
| LessonService > drop olmayan ders için NotFoundError fırlatır | passed |
| LessonService > drop sonrası öğrencinin programı o dersi içermez | passed |
| LessonService > enroll boş öğrenci adını RangeError ile reddeder | passed |
| LessonService > enroll koltuk sayısı kadar öğrenciye izin verir, fazlasını RangeError ile reddeder | passed |
| LessonService > enroll olmayan ders için NotFoundError fırlatır | passed |
| LessonService > enroll zaten kayıtlı öğrenciyi RangeError ile reddeder | passed |
| LessonService > enroll öğrenci iki derste iken üçüncü derse kaydını kabul eder | passed |
| LessonService > enroll öğrenci üç derse kayıtlıysa dördüncü derse RangeError fırlatır | passed |
| LessonService > enroll öğrenciyi derse ekler | passed |
| LessonService > freeSeats dolu derste 0 döndürür | passed |
| LessonService > freeSeats kalan koltuk sayısını döndürür | passed |
| LessonService > freeSeats olmayan ders için NotFoundError fırlatır | passed |
| LessonService > openLesson aynı kodla ikinci kez RangeError fırlatır | passed |
| LessonService > openLesson dersi oluşturup depoya ekler ve döndürür | passed |
| LessonService > openLesson geçersiz kod için RangeError fırlatır | passed |
| LessonService > schedule hiç dersi olmayan öğrenci için boş dizi döndürür | passed |
| LessonService > schedule öğrencinin derslerini kodlarına göre sıralı döndürür | passed |
| LessonService setSeats > açılmış dersin koltuk sayısı setSeats ile artırılabilir | passed |
| LessonService setSeats > açılmış dersin koltuk sayısı setSeats ile azaltılabilir | passed |
| LessonService setSeats > kayıtlı öğrenci sayısına eşit koltuk sayısı kabul edilir | passed |
| LessonService setSeats > kayıtlı öğrenci sayısının altındaki koltuk sayısı RangeError fırlatır ve koltuk ile kayıtlar de | passed |
| LessonService setSeats > setSeats 0, negatif veya tam sayı olmayan değeri RangeError ile reddeder ve koltuk sayısı değiş | passed |
| LessonService setSeats > setSeats açılmamış ders için NotFoundError fırlatır | passed |
| LessonService setSeats > setSeats dersin kodunu, başlığını ve kayıtlı öğrencilerini değiştirmez | passed |
| LessonService setSeats > setSeats ile artırılan koltuk sayısı yeni öğrenci kaydına izin verir ve sonrası dolu derste Ran | passed |
| LessonService setSeats > setSeats koltuk sayısını tam 1 olarak kabul eder | passed |
| LessonService setSeats > setSeats sonrası snapshot yeni koltuk sayısını gösterir | passed |
| LessonService setSeats > setSeats yalnız hedef dersin koltuk sayısını değiştirir | passed |
| LessonService transfer > NotFoundError durumunda iki dersin kayıtları değişmez | passed |
| LessonService transfer > RangeError durumunda iki dersin kayıtları değişmez | passed |
| LessonService transfer > fromCode dersi yoksa transfer NotFoundError fırlatır | passed |
| LessonService transfer > fromCode ile toCode aynıyken öğrenci o derse kayıtlıysa transfer RangeError fırlatır | passed |
| LessonService transfer > toCode da tek boş koltuk kaldığında transfer kabul edilir | passed |
| LessonService transfer > toCode dersi yoksa transfer NotFoundError fırlatır ve öğrenci fromCode dersinde kalır | passed |
| LessonService transfer > toCode doluysa (kayıt sayısı koltuk sayısına eşit) transfer RangeError fırlatır | passed |
| LessonService transfer > transfer başarılı olduğunda hiçbir değer döndürmez | passed |
| LessonService transfer > transfer yalnızca adı verilen öğrenciyi taşır, diğer öğrenciler fromCode dersinde kalır | passed |
| LessonService transfer > transfer öğrenciyi fromCode dersinden çıkarıp toCode dersine ekler | passed |
| LessonService transfer > öğrenci fromCode dersine kayıtlı değilse transfer RangeError fırlatır | passed |
| LessonService transfer > öğrenci zaten toCode dersine kayıtlıysa transfer RangeError fırlatır | passed |
| LessonService transfer > üç ders sınırı transfері engellemez ve öğrencinin ders sayısı değişmez | passed |
