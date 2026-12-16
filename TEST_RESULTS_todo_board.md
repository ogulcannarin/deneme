# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts0413a531936a).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TodoBoard.add > add başlığı verildiği gibi saklar, boşlukları kırpmaz | passed |
| TodoBoard.add > add boş başlıkta RangeError fırlatır | passed |
| TodoBoard.add > add dönen değer verilen başlık ve önceliğe sahip, done değeri false olan bir TodoItem döndürür | passed |
| TodoBoard.add > add tek karakterlik boşluk olmayan başlığı kabul eder | passed |
| TodoBoard.add > add yalnızca boşluklardan oluşan başlıkta RangeError fırlatır | passed |
| TodoBoard.add > ilk eklenen görevin id değeri 1, ikincinin 2 olur | passed |
| TodoBoard.complete > complete boş panoda herhangi bir id için RangeError fırlatır | passed |
| TodoBoard.complete > complete ile işaretlenen görev pending listesinden çıkar | passed |
| TodoBoard.complete > complete ile işaretlenen görev stats içinde done sayısını artırır | passed |
| TodoBoard.complete > complete var olmayan id için RangeError fırlatır | passed |
| TodoBoard.complete > zaten tamamlanmış bir görevi tekrar complete etmek hata fırlatmaz ve durumu değiştirmez | passed |
| TodoBoard.pending > pending aynı öncelikteki görevleri eklenme sırasıyla listeler | passed |
| TodoBoard.pending > pending boş panoda boş dizi döndürür | passed |
| TodoBoard.pending > pending yalnızca tamamlanmamış görevleri döndürür | passed |
| TodoBoard.pending > pending öncelik sırasını high, medium, low olarak uygular | passed |
| TodoBoard.remove > remove boş panoda RangeError fırlatır | passed |
| TodoBoard.remove > remove daha önce silinmiş bir id için RangeError fırlatır | passed |
| TodoBoard.remove > remove id 0 için RangeError fırlatır | passed |
| TodoBoard.remove > remove panoda olmayan id için RangeError fırlatır | passed |
| TodoBoard.remove > remove tamamlanmış bir görevi siler ve done sayısını azaltır | passed |
| TodoBoard.remove > remove verilen id'li görev silindiğinde diğer görevler panoda kalır | passed |
| TodoBoard.remove > remove verilen id'li görevi panodan siler ve pending listesinde görünmez | passed |
| TodoBoard.remove > silinen bir görevin id değeri yeni eklenen görevlere verilmez | passed |
| TodoBoard.stats > boş panoda stats total ve done değerlerini 0 döndürür | passed |
| TodoBoard.stats > stats pending tamamlanmamış görev sayısını döndürür | passed |
| TodoBoard.stats > stats silinen görevleri total ve pending hesabına katmaz | passed |
| TodoBoard.stats > stats toplam eklenen görev sayısını ve tamamlananları döndürür | passed |
| TodoBoard.stats > stats total, done ve pending alanlarını içeren bir nesne döndürür | passed |
