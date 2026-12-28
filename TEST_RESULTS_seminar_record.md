# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `seminar_record_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts5179da39a459).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 61 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestSeminarCancel > Cancel, birden fazla yerleşemeyen öğrenciyi ad sırasına göre sıralı olarak döndürür | passed |
| TestSeminarCancel > Cancel, hedef olarak iptal edilen seminerin kendisi verilirse ErrSeminarRule döndürür ve hiçbir kayı | passed |
| TestSeminarCancel > Cancel, hedef seminer daha önce iptal edilmişse ErrSeminarNotFound döndürür ve iptal edilen seminer  | passed |
| TestSeminarCancel > Cancel, hedef seminer yoksa öğrencisi olmayan seminerde bile ErrSeminarNotFound döndürür ve iptal ed | passed |
| TestSeminarCancel > Cancel, hedefte az boş koltuk varsa öğrencileri ad sırasıyla yerleştirir ve yerleşemeyenleri sıralı  | passed |
| TestSeminarCancel > Cancel, hedefte boş koltuk yoksa tüm öğrencileri yerleşemeyenler listesine koyar ve hedefin kaydını  | passed |
| TestSeminarCancel > Cancel, hedefte yeterli koltuk varsa tüm öğrencileri hedefe ekler, boş liste döndürür ve iptal edile | passed |
| TestSeminarCancel > Cancel, hedefte zaten kayıtlı olan öğrenci yeni koltuk kullanmadan yerleşmiş sayılır ve yerleşemeyen | passed |
| TestSeminarCancel > Cancel, iptal edilecek seminer yoksa ErrSeminarNotFound döndürür ve depo değişmez | passed |
| TestSeminarCancel > Cancel, iptal edilen seminerin kodunu depodan kaldırır; Get, Codes ve Snapshot onu içermez | passed |
| TestSeminarCancel > Cancel, öğrencisi olmayan seminerin iptali hata vermeden tamamlanır ve boş liste döndürür | passed |
| TestSeminarRecord > NewSeminar, '|' veya satır sonu içeren başlığı ErrBadSeminar ile reddeder | passed |
| TestSeminarRecord > NewSeminar, boş başlığı ErrBadSeminar ile reddeder | passed |
| TestSeminarRecord > NewSeminar, koltuk sayısı 1'den küçükse ErrBadSeminar ile reddeder ve 1'i kabul eder | passed |
| TestSeminarRecord > NewSeminar, sınır kodları AAA000 ve ZZZ999 kabul eder | passed |
| TestSeminarRecord > NewSeminar, üç büyük ASCII harf ve ardından üç rakamdan oluşan kodu kabul eder ve alanları olduğu gi | passed |
| TestSeminarRecord > NewSeminar, üç harf ve üç rakam biçiminde olmayan kodları ErrBadSeminar ile reddeder | passed |
| TestSeminarRepo > Add aynı kod varsa ErrDuplicateSeminar döndürür ve ilk seminer korunur | passed |
| TestSeminarRepo > Add bir seminer saklar ve Get onu değiştirmeden döndürür | passed |
| TestSeminarRepo > Add, seminer kurallarını denetlemeden geçersiz bir seminer de saklar | passed |
| TestSeminarRepo > Codes tüm kodları artan sırada döndürür | passed |
| TestSeminarRepo > Get bilinmeyen kod için ErrSeminarNotFound döndürür | passed |
| TestSeminarRepo > NewSeminarRepo boş bir depo verir: Codes boş, Snapshot boş metin döndürür | passed |
| TestSeminarRepo > RestoreSeminars, Snapshot metninden aynı veriyi geri kurar | passed |
| TestSeminarRepo > RestoreSeminars, alan sayısı 4 olmayan satırda ErrBadSnapshot döndürür | passed |
| TestSeminarRepo > RestoreSeminars, boş metinden boş bir depo verir | passed |
| TestSeminarRepo > RestoreSeminars, geçersiz seminer içeren satırda ErrBadSnapshot döndürür | passed |
| TestSeminarRepo > RestoreSeminars, koltuk sayısı tam sayı değilse ErrBadSnapshot döndürür | passed |
| TestSeminarRepo > RestoreSeminars, tekrarlanan kodda ErrBadSnapshot döndürür | passed |
| TestSeminarRepo > SetStudents mevcut öğrenci listesini değiştirir | passed |
| TestSeminarRepo > Snapshot, her seminer için koda göre sıralı CODE|seats|title|students satırı yazar | passed |
| TestSeminarRepo > Snapshot, öğrencisi olmayan seminerde öğrenci alanını boş bırakır | passed |
| TestSeminarRepo > Students ve SetStudents, bilinmeyen seminer için ErrSeminarNotFound döndürür | passed |
| TestSeminarRepo > Students, saklanan öğrencileri artan sırada döndürür | passed |
| TestSeminarRepo > Students, öğrencisi olmayan seminer için boş liste döndürür | passed |
| TestSeminarService > Drop kaydı kaldırır; boş koltuk ve program bunu yansıtır | passed |
| TestSeminarService > Drop, seminer yoksa ErrSeminarNotFound döndürür | passed |
| TestSeminarService > Drop, öğrenci kayıtlı değilse ErrSeminarRule döndürür | passed |
| TestSeminarService > Enroll, bir öğrenci üç seminere kayıtlıyken dördüncüyü ErrSeminarRule ile reddeder, üçüncüyü kabul  | passed |
| TestSeminarService > Enroll, boş öğrenci adını veya ',', '|' ya da satır sonu içeren adı ErrSeminarRule ile reddeder | passed |
| TestSeminarService > Enroll, koltuk sayısı kadar öğrenciyi kabul eder ve fazlasını ErrSeminarRule ile reddeder | passed |
| TestSeminarService > Enroll, seminer yoksa ErrSeminarNotFound döndürür | passed |
| TestSeminarService > Enroll, öğrenci zaten kayıtlıysa ErrSeminarRule döndürür | passed |
| TestSeminarService > Enroll, öğrenciyi kaydeder; Students ve Schedule bunu gösterir | passed |
| TestSeminarService > FreeSeats, bilinmeyen seminer için ErrSeminarNotFound döndürür | passed |
| TestSeminarService > FreeSeats, koltuk sayısından kayıtlı öğrenci sayısını çıkarır | passed |
| TestSeminarService > NewSeminarService, depoyu sarar ve Open seminer oluşturup depoya ekler | passed |
| TestSeminarService > Open geçersiz alanlarda ErrBadSeminar döndürür ve hiçbir şey eklemez | passed |
| TestSeminarService > Schedule, hiçbir seminer olmayan öğrenci için boş liste döndürür | passed |
| TestSeminarService > Schedule, öğrencinin seminer kodlarını sıralı döndürür | passed |
| TestSeminarTransfer > Transfer, from seminarı yoksa ErrSeminarNotFound döndürür | passed |
| TestSeminarTransfer > Transfer, from seminerinde kayıtlı olmayan öğrenci için ErrSeminarRule döndürür ve hiçbir kaydı de | passed |
| TestSeminarTransfer > Transfer, from ve to aynı seminer olduğunda ErrSeminarRule döndürür ve kayıt değişmez | passed |
| TestSeminarTransfer > Transfer, from yoksa öğrenci to seminerinde kayıtlı olsa bile ErrSeminarNotFound döndürür | passed |
| TestSeminarTransfer > Transfer, hiçbir seminer yoksa ve öğrenci hiçbir yerde kayıtlı değilse ErrSeminarNotFound döndürür | passed |
| TestSeminarTransfer > Transfer, to seminarı yoksa ErrSeminarNotFound döndürür ve from kaydı değişmez | passed |
| TestSeminarTransfer > Transfer, to seminerinde tam bir boş koltuk varken taşımayı kabul eder | passed |
| TestSeminarTransfer > Transfer, to seminerinin koltukları doluysa ErrSeminarRule döndürür ve hiçbir kayıt değişmez | passed |
| TestSeminarTransfer > Transfer, öğrenci to seminerinde zaten kayıtlıysa ErrSeminarRule döndürür ve hiçbir kayıt değişmez | passed |
| TestSeminarTransfer > Transfer, öğrenci üç seminere kayıtlıyken taşımayı kabul eder ve kayıt sayısı üç olarak kalır | passed |
| TestSeminarTransfer > Transfer, öğrenciyi from seminerinden çıkarıp to seminerine ekler; her iki seminerin listesi buna  | passed |
