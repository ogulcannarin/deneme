# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts6c5165597def).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestMedian > Median girdi dilimini değiştirmez | passed |
| TestMedian > boş dilimde Median, ErrEmpty hatası döner | passed |
| TestMedian > tek elemanlı dilimde o eleman döner: [7] için 7 | passed |
| TestMedian > tek sayıda elemanda ortadaki eleman döner: [3,1,2] için 2 | passed |
| TestMedian > çift sayıda elemanda ortadaki ikisinin ortalaması döner: [4,1,3,2] için 2.5 | passed |
| TestMode > boş dilimde Mode, ErrEmpty hatası döner | passed |
| TestMode > en sık geçen değeri döner: [1,2,2,3] için 2 | passed |
| TestMode > eşitlikte en küçük değeri döner: [5,3,5,3,9] için 3 | passed |
| TestMode > negatif değerlerde eşitlikte en küçüğü döner: [10,-1,-1,10] için -1 | passed |
| TestMode > sıralı olmayan dilimde de en sık değeri döner: [7,1,7,2,1,7] için 7 | passed |
| TestRange > boş dilimde Range, ErrEmpty hatası döner | passed |
| TestRange > en büyük eksi en küçük değeri döner: [3,9,1,4] için 8 | passed |
| TestRange > negatif değerlerle doğru çalışır: [-5,-2,-9] için 7 | passed |
| TestRange > tek elemanlı dilimde Range 0 döner: [5] için 0 | passed |
