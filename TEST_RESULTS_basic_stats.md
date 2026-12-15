# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsd503b1b4a86a).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestMedian > boş dilimde Median ErrEmpty hatasını döndürür | passed |
| TestMedian > girdi dilimini değiştirmez | passed |
| TestMedian > tek elemanlı dilimde o elemanı döndürür | passed |
| TestMedian > tek sayıda elemanda ortanca ortadaki değeri döndürür ve hata nil olur | passed |
| TestMedian > çift sayıda elemanda ortadaki iki değerin ortalamasını döndürür | passed |
| TestMode > boş dilimde Mode ErrEmpty hatasını döndürür | passed |
| TestMode > en sık geçen değeri döndürür | passed |
| TestMode > eşitlikte en küçük değeri döndürür | passed |
| TestMode > negatif değerlerde eşitlikte en küçük değeri döndürür | passed |
| TestMode > tek elemanlı dilimde o değeri döndürür | passed |
| TestRange > boş dilimde Range ErrEmpty hatasını döndürür | passed |
| TestRange > en büyük eksi en küçük değeri döndürür | passed |
| TestRange > tek elemanlı dilimde 0 döndürür | passed |
