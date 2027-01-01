# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `num_summary_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts528327f3e4e2).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestErrEmpty > ErrEmpty Median, Mode ve Range tarafından aynı hata değeri olarak döndürülür | passed |
| TestMean > Mean aritmetik ortalamayı döndürür | passed |
| TestMean > Mean boş dilimde ErrEmpty döndürür | passed |
| TestMean > Mean negatif ve pozitif karışımında ortalamayı döndürür | passed |
| TestMean > Mean tek elemanda o elemanı döndürür | passed |
| TestMedian > Median boş dilimde ErrEmpty döndürür | passed |
| TestMedian > Median girdi dilimini değiştirmez | passed |
| TestMedian > tek elemanlı dilimde Median o elemanı ve nil hatayı döndürür | passed |
| TestMedian > tek sayıda elemanda Median ortadaki değeri döndürür | passed |
| TestMedian > çift sayıda elemanda Median ortadaki iki değerin ortalamasını döndürür | passed |
| TestMode > Mode boş dilimde ErrEmpty döndürür | passed |
| TestMode > Mode en sık değeri eşitlikten önce gelse de seçer | passed |
| TestMode > Mode en sık geçen değeri döndürür | passed |
| TestMode > Mode eşitlikte girdide ilk görülen değeri döndürür | passed |
| TestMode > Mode eşitlikte ilk görülen 1 değerini döndürür | passed |
| TestMode > Mode negatif değerlerde eşitlikte girdide ilk görülen değeri döndürür | passed |
| TestRange > Range boş dilimde ErrEmpty döndürür | passed |
| TestRange > Range en büyük eksi en küçük değeri döndürür | passed |
| TestRange > Range tek elemanlı dilimde 0 döndürür | passed |
| TestRange > Range yalnız negatif değerlerle doğru farkı döndürür | passed |
