# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts8984a6fe5048).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestJobSpec > ID boş olan iş Validate ile ErrInvalidJob verir | passed |
| TestJobSpec > Job alanları ID ve Priority ile okunabilir ve geçerli bir iş Validate'ten nil döner | passed |
| TestJobSpec > Priority 0, 6 ve -1 olan işler Validate ile ErrInvalidJob verir | passed |
| TestJobSpec > Priority 1 ve 5 sınır değerleri ile boş olmayan ID geçerlidir | passed |
| TestJobSpec > Priority 2, 3 ve 4 olan işler Validate ile nil döner | passed |
| TestQueue > Aynı ID'li iş zaten kuyruktaysa Push ErrDuplicate verir ve yenisi eklenmez | passed |
| TestQueue > Boş kuyrukta Pop ErrEmpty verir ve sıfır değerli Job döner | passed |
| TestQueue > Eşit öncelikli işlerde Pop önce eklenen işi döndürür (FIFO) | passed |
| TestQueue > Geçerli ve yinelenmeyen iş Push ile eklenir, nil döner ve Len artar | passed |
| TestQueue > Geçersiz iş Push ile ErrInvalidJob verir ve kuyruğa eklenmez | passed |
| TestQueue > Len kuyruktaki iş sayısını Push ve Pop ile doğru izler | passed |
| TestQueue > NewQueue boş bir kuyruk döndürür ve Len 0'dır | passed |
| TestQueue > Pop döndürdüğü işi kuyruktan çıkarır ve Len azalır | passed |
| TestQueue > Pop en yüksek öncelikli işi önce döndürür; 5, 1'den önce gelir | passed |
