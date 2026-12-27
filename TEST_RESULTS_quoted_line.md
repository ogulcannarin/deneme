# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `quoted_line.test.ts`, the acceptance suite the task owner approved before any code was written (tse88be530b959).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 41 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Table > başlık alanı tırnaklıysa parseLine ile okunur ve virgül içeren ad ile bulunur | passed |
| Table > başlıktan az alanlı veri satırı RangeError fırlatır | passed |
| Table > başlıktan çok alanlı veri satırı RangeError fırlatır | passed |
| Table > bozuk tırnaklı başlık satırı RangeError fırlatır | passed |
| Table > bozuk tırnaklı veri satırı RangeError fırlatır | passed |
| Table > boş satırlar atlanır ve veri satırı sayılmaz | passed |
| Table > column adı verilen sütunun değerlerini satır sırasıyla döndürür | passed |
| Table > columns() başlık satırındaki sütun adlarını başlık sırasıyla string dizisi olarak döndürür | passed |
| Table > columns() ile dönen diziyi değiştirmek tablonun sonraki columns() sonucunu değiştirmez | passed |
| Table > columns() tırnaklı başlık alanlarını parseLine ile okur ve virgül içeren adı tek alan olarak döndürür | passed |
| Table > filter alan değerlerini kırpmaz: boşluklu alan ile kırpılmış değer eşleşmez | passed |
| Table > filter başlıkta olmayan sütun adı için RangeError fırlatır | passed |
| Table > filter boş string değeri boş alanla eşleşir | passed |
| Table > filter eşleşme yoksa boş dizi döndürür | passed |
| Table > filter her satırı o satırın tüm alan dizisi olarak döndürür | passed |
| Table > filter karşılaştırması büyük-küçük harfe duyarlıdır | passed |
| Table > filter tırnaklı alanın içindeki virgüllü değeri tam olarak eşleştirir | passed |
| Table > filter veri satırı yoksa boş dizi döndürür | passed |
| Table > filter(name, value) adı name olan sütunda değeri tam olarak value olan veri satırlarını dosyadaki sırayla döndür | passed |
| Table > ilk satır başlıktır ve rows() başlık dışındaki veri satırlarının sayısını döndürür | passed |
| Table > satırlar 
 karakteriyle ayrılır ve her satır bir veri satırıdır | passed |
| Table > tırnaklı veri alanındaki virgül alanı bölmez | passed |
| Table > var olmayan sütun adı için column RangeError fırlatır | passed |
| Table > yalnız başlık içeren tablo rows() ile 0 döndürür | passed |
| parseLine > boş tırnaklı alan boş string olarak okunur | passed |
| parseLine > kapanmamış tırnak RangeError fırlatır | passed |
| parseLine > kapanış tırnağının ardından virgül veya satır sonu dışında karakter gelirse RangeError fırlatır | passed |
| parseLine > kapanış tırnağının hemen ardından satır sonu gelen tırnaklı son alan kabul edilir | passed |
| parseLine > kapanış tırnağının hemen ardından virgül gelen tırnaklı alan kabul edilir | passed |
| parseLine > tırnaklı alan içindeki iki çift tırnak tek bir çift tırnak karakteri üretir | passed |
| parseLine > tırnaklı alan içindeki virgül alanı bölmez | passed |
| parseLine > virgülle ayrılmış alanları sırayla bir dizi olarak döndürür | passed |
| toCsv > alan değerleri baştaki ve sondaki boşlukları korur ve boş alan olduğu gibi yazılır | passed |
| toCsv > tek alanlı boş satır çift tırnak içinde yazılır ve okunduğunda satır kaybolmaz | passed |
| toCsv > toCsv tabloyu değiştirmez ve art arda çağrılar aynı sonucu verir | passed |
| toCsv > toCsv çıktısı yeniden new Table ile okunduğunda columns, rows, column ve filter sonuçları aynı kalır | passed |
| toCsv > toCsv: başlık satırı ardından her veri satırı sırasıyla, satırlar 
 ile ayrılmış ve sonunda satır sonu olmadan d | passed |
| toCsv > veri satırı olmayan tablonun toCsv sonucu yalnız başlık satırıdır | passed |
| toCsv > virgül içeren alan çift tırnak içine alınır ve virgül içeren alan çift tırnak içine alınır | passed |
| toCsv > virgül içeren başlık adı çift tırnak içine alınır ve okununca aynı kalır | passed |
| toCsv > çift tırnak içeren alan her çift tırnağı iki çift tırnak olarak yazılarak çift tırnak içine alınır | passed |
