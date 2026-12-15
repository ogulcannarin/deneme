# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts0933b4992c32).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestJobValidate > ID boşsa Validate ErrInvalidJob döndürür | passed |
| TestJobValidate > Priority 0 ise Validate ErrInvalidJob döndürür | passed |
| TestJobValidate > Priority 1, 3 ve 5 ile dolu ID geçerlidir ve Validate nil döndürür | passed |
| TestJobValidate > Priority 6 ise Validate ErrInvalidJob döndürür | passed |
| TestQueueLen > Len kuyruktaki iş sayısını verir ve Pop sonrası azalır | passed |
| TestQueueLen > yeni kuyruğun Len değeri 0 dır | passed |
| TestQueuePop > Pop en yüksek öncelikli işi önce çıkarır | passed |
| TestQueuePop > Pop ile çıkarılan işin ID si tekrar Push edilebilir | passed |
| TestQueuePop > boş kuyrukta Pop ErrEmpty döndürür | passed |
| TestQueuePop > eşit önceliklerde Pop önce eklenen işi döndürür | passed |
| TestQueuePush > geçersiz iş Push ile ErrInvalidJob döner ve kuyruğa eklenmez | passed |
| TestQueuePush > kuyrukta olan bir ID ile Push ErrDuplicate döner ve iş eklenmez | passed |
| TestQueuePush > yeni ID ile geçerli iş Push nil döndürür ve Len artar | passed |
