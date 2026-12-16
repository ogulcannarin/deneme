# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `outlay_record_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsff94c30484f4).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 51 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestOutlayRecord > ay 00, 13 ve gün 00, 32 ErrBadOutlay verir | passed |
| TestOutlayRecord > boş kategori ve a-z dışı karakter içeren kategori ErrBadOutlay verir | passed |
| TestOutlayRecord > boş not kabul edilir ve Note boş metin olarak saklanır | passed |
| TestOutlayRecord > cents 0 ve negatif değer ErrBadOutlay verir | passed |
| TestOutlayRecord > cents 1 kabul edilir | passed |
| TestOutlayRecord > gün 2024-01-01 ve 2024-12-31 kabul edilir (ay 01 ve 12 sınırları) | passed |
| TestOutlayRecord > gün YYYY-AA-GG biçimi dışındaki metinler ErrBadOutlay verir | passed |
| TestOutlayRecord > id -1 ErrBadOutlay verir | passed |
| TestOutlayRecord > id 0 ErrBadOutlay verir | passed |
| TestOutlayRecord > id 1 kabul edilir ve alanlar korunur | passed |
| TestOutlayRecord > kategori 'a' ve 'z' kabul edilir | passed |
| TestOutlayRecord > not CR satır sonu içerirse ErrBadOutlay verir | passed |
| TestOutlayRecord > not LF satır sonu içerirse ErrBadOutlay verir | passed |
| TestOutlayRecord > not virgül içerirse ErrBadOutlay verir | passed |
| TestOutlayRecord > not virgül ve satır sonu dışındaki karakterleri kabul eder ve aynen saklar | passed |
| TestOutlayRecord > takvim denetimi yok: 2023-02-30 kabul edilir | passed |
| TestOutlayRepo > Add edilen gider All içinde bulunur | passed |
| TestOutlayRepo > All Day'e, eşitlikte ID'ye göre sıralar | passed |
| TestOutlayRepo > FromCSV 5 sütunlu satırdaki notu Note alanına okur | passed |
| TestOutlayRepo > FromCSV ToCSV ile yazılan notları aynen geri okur | passed |
| TestOutlayRepo > FromCSV, ToCSV çıktısını aynı kayıtlara geri okur | passed |
| TestOutlayRepo > Remove var olan ID'yi siler ve hata vermez | passed |
| TestOutlayRepo > Remove yoksa ErrOutlayNotFound verir | passed |
| TestOutlayRepo > ToCSV başlığı tam olarak id,day,category,cents,note, satırlar ID sırasında ve sonda satır sonu yok | passed |
| TestOutlayRepo > aynı ID ile Add ErrDuplicateOutlay verir | passed |
| TestOutlayRepo > başlık farklıysa FromCSV ErrBadCSV verir | passed |
| TestOutlayRepo > boş depo için ToCSV yalnızca başlık satırını verir | passed |
| TestOutlayRepo > eski 4 sütunlu başlık FromCSV ile ErrBadCSV verir | passed |
| TestOutlayRepo > geçersiz kayıt içeren CSV ErrBadCSV verir | passed |
| TestOutlayRepo > satırda 4 veya 6 alan varsa ErrBadCSV verir | passed |
| TestOutlayRepo > sayı alanı tam sayı değilse ErrBadCSV verir | passed |
| TestOutlayRepo > tekrar eden id içeren CSV ErrBadCSV verir | passed |
| TestOutlayRepo > yeni depo boştur: All boş bir dilim döndürür | passed |
| TestOutlayService > ByCategory boş ay için boş harita verir | passed |
| TestOutlayService > ByCategory geçersiz ay için ErrBadMonth verir | passed |
| TestOutlayService > ByCategory kategori toplamlarını verir; harcaması olmayan kategori yer almaz | passed |
| TestOutlayService > Largest Cents azalan, eşitlikte ID artan sıralar | passed |
| TestOutlayService > Largest n, harcama sayısından büyükse hepsini döndürür | passed |
| TestOutlayService > Largest negatif n için ErrBadCount verir | passed |
| TestOutlayService > Largest(0) boş dilim döndürür | passed |
| TestOutlayService > Largest(2) dört kayıttan en büyük iki kaydı döndürür | passed |
| TestOutlayService > MonthTotal ay 00 ve 13 için ErrBadMonth, 01 ve 12 kabul edilir | passed |
| TestOutlayService > MonthTotal ayın harcamalarının toplamını verir | passed |
| TestOutlayService > MonthTotal biçimi YYYY-AA olmayan değerde ErrBadMonth verir | passed |
| TestOutlayService > MonthTotal harcaması olmayan ay için 0 verir | passed |
| TestOutlayService > NewOutlayService verilen depoyu Repo alanına koyar | passed |
| TestOutlayService > Record boş depoda ID 1 verir, sonra en büyük ID + 1 verir | passed |
| TestOutlayService > Record geçersiz gün, kategori veya cents için ErrBadOutlay verir | passed |
| TestOutlayService > Record geçersiz not için ErrBadOutlay verir | passed |
| TestOutlayService > Record kaydı depoya ekler | passed |
| TestOutlayService > Record notu depoya saklar ve döndürülen kayıt notu taşır | passed |
