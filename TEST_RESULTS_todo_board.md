# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts136c53722fa1).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TodoBoard > add boş başlıkta RangeError fırlatır | passed |
| TodoBoard > add boşluklar atıldıktan sonra dolu kalan başlığı kabul eder | passed |
| TodoBoard > add sadece boşluklardan oluşan başlıkta RangeError fırlatır | passed |
| TodoBoard > add verilen başlık, öncelik ve done = false ile bir TodoItem döndürür | passed |
| TodoBoard > complete olmayan bir kimlik için RangeError fırlatır | passed |
| TodoBoard > complete verilen kimlikli öğeyi tamamlanmış yapar | passed |
| TodoBoard > complete zaten tamamlanmış bir öğe için hata vermez ve durumu değiştirmez | passed |
| TodoBoard > ilk eklenen öğe 1 kimliğini, sonraki öğe 2 kimliğini alır | passed |
| TodoBoard > pending aynı öncelikteki öğeleri eklenme sırasıyla verir | passed |
| TodoBoard > pending tüm öğeler tamamlanmışsa boş dizi döndürür | passed |
| TodoBoard > pending yalnızca tamamlanmamış öğeleri döndürür | passed |
| TodoBoard > pending öncelik sırasını high, medium, low olarak verir | passed |
| TodoBoard > stats boş pano için total 0 ve done 0 döndürür | passed |
| TodoBoard > stats total ve done değerlerini doğru döndürür | passed |
