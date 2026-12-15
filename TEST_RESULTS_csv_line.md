# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts8a5a5e0c7fbb).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Table > başlıktan farklı alan sayılı veri satırı RangeError fırlatır | passed |
| Table > boş satırlar veri satırı sayılmaz | passed |
| Table > column(ad) başlık hariç yalnızca veri satırlarındaki değerleri satır sırasıyla verir | passed |
| Table > ilk satır başlık, 
 ile ayrılan sonraki satırlar veri ve rows() veri satır sayısını verir | passed |
| Table > olmayan sütun adı için column RangeError fırlatır | passed |
| Table > tırnaklı başlık adı column ile bulunur | passed |
| Table > tırnaklı veri alanındaki virgül column sonucunda alanın değerinde kalır | passed |
| Table > veri satırındaki kapanmamış tırnak RangeError olarak yayılır | passed |
| Table > yalnızca başlık olan tabloda rows() 0 döner | passed |
| parseLine > ayırıcı virgüllere göre alanları böler | passed |
| parseLine > kapanmamış tırnak RangeError fırlatır | passed |
| parseLine > kapanış tırnağından sonra satır sonu gelirse hata vermez | passed |
| parseLine > kapanış tırnağından sonra virgül veya satır sonu dışında karakter gelirse RangeError fırlatır | passed |
| parseLine > satır sonundaki virgül boş son alan üretir | passed |
| parseLine > tırnaklı alan içindeki iki çift tırnak tek bir çift tırnak üretir | passed |
| parseLine > tırnaklı boş alan boş dize olur | passed |
| parseLine > çift tırnaklı alan içindeki virgül alanın değerinde kalır | passed |
