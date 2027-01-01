# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts751a9d7e224a).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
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
| TodoBoard.stats > boş panoda stats total ve done değerlerini 0 döndürür | passed |
| TodoBoard.stats > stats toplam eklenen görev sayısını ve tamamlananları döndürür | passed |
