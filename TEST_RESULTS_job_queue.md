# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts27c9a33dc75c).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestJobValidate > ID boşsa Validate ErrInvalidJob döndürür | passed |
| TestJobValidate > Priority 0 veya -1 ise Validate ErrInvalidJob döndürür | passed |
| TestJobValidate > Priority 1 ve 5 sınır değerleri Validate'te kabul edilir (nil döner) | passed |
| TestJobValidate > Priority 6 ise Validate ErrInvalidJob döndürür | passed |
| TestJobValidate > boş olmayan ID ve Priority 2, 3, 4 ile Validate nil döndürür | passed |
| TestQueueLen > Len kuyruktaki iş sayısını Push ve Pop ile doğru günceller | passed |
| TestQueuePop > Pop döndürdüğü işi kuyruktan çıkarır | passed |
| TestQueuePop > Pop en yüksek öncelikli işi önce döndürür | passed |
| TestQueuePop > boş kuyrukta Pop ErrEmpty döndürür | passed |
| TestQueuePop > eşit öncelikte Pop önce eklenen işi döndürür | passed |
| TestQueuePush > NewQueue yeni boş bir kuyruk döndürür (Len 0) | passed |
| TestQueuePush > Pop ile çıkarılan ID tekrar Push edilebilir | passed |
| TestQueuePush > aynı ID ile ikinci Push ErrDuplicate döndürür ve kuyruk değişmez | passed |
| TestQueuePush > geçerli ve yeni ID'li iş Push ile nil döner ve kuyruğa eklenir | passed |
| TestQueuePush > geçersiz iş Push ile ErrInvalidJob hatası verir ve kuyruğa eklenmez | passed |
