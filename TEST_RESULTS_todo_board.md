# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (tsfd1ea6f6b2cb).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Priority ve TodoItem tipleri > add döndürdüğü öğe id, title, priority ve done alanlarını taşır; yeni öğenin done değeri  | passed |
| Priority ve TodoItem tipleri > add her üç önceliği (low, medium, high) olduğu gibi saklar ve döndürür | passed |
| TodoBoard.add > başlık boşluklar kırpıldığında boşsa RangeError fırlatır (boş metin) | passed |
| TodoBoard.add > başlık yalnızca boşluklardan oluşuyorsa RangeError fırlatır | passed |
| TodoBoard.add > boşluk içeren ama kırpınca boş kalmayan başlık kabul edilir ve öğe döner | passed |
| TodoBoard.add > id 1 ile başlar ve her eklenen öğede bir artar | passed |
| TodoBoard.complete > var olmayan bir id için RangeError fırlatır | passed |
| TodoBoard.complete > verilen id’li öğeyi tamamlanmış olarak işaretler (bekleyenler listesinden çıkar) | passed |
| TodoBoard.complete > zaten tamamlanmış bir öğeyi tekrar complete etmek hata fırlatmaz ve durumu değiştirmez | passed |
| TodoBoard.pending > aynı öncelikteki öğeler eklenme sırasını korur | passed |
| TodoBoard.pending > tamamlanmamış öğeleri önceliğe göre sıralar: high, sonra medium, sonra low | passed |
| TodoBoard.pending > tamamlanmış öğeleri listeye dahil etmez | passed |
| TodoBoard.stats > boş bir tahtada total ve done ikisi de 0 döner | passed |
| TodoBoard.stats > total tamamlananlar dahil tahtadaki tüm öğe sayısını, done ise tamamlanan öğe sayısını verir | passed |
