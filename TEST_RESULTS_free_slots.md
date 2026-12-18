# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `free_slots_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts0bda285c5fe9).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestEarliestSlot > EarliestSlot Start >= End meşguliyet için ErrInvalidInterval döner | passed |
| TestEarliestSlot > EarliestSlot dayStart >= dayEnd için ErrInvalidWindow döner | passed |
| TestEarliestSlot > EarliestSlot herkes boşsa pencere başından {dayStart, dayStart+length} döner | passed |
| TestEarliestSlot > EarliestSlot length 0 ve negatif için ErrInvalidWindow döner | passed |
| TestEarliestSlot > EarliestSlot length 180 tam boşluğa sığar: {720,900} döner | passed |
| TestEarliestSlot > EarliestSlot length 181 için ErrNoSlot döner | passed |
| TestEarliestSlot > EarliestSlot length 90 ile ilk uygun boşluğun başından {720,810} döner | passed |
| TestEarliestSlot > EarliestSlot pencere dışına taşan ve çakışan meşguliyeti kırpar | passed |
| TestEarliestSlot > EarliestSlot tam uzunluktaki boşluğun başlangıcını döner: length 40 → {960,1000} | passed |
| TestEarliestSlot > EarliestSlot örnekte length 60 ile {540,600} döner | passed |
| TestFreeSlots > FreeSlots Start >= End olan meşguliyet için ErrInvalidInterval döner | passed |
| TestFreeSlots > FreeSlots busy boşken tüm pencereyi tek boşluk olarak döner | passed |
| TestFreeSlots > FreeSlots dayStart >= dayEnd için ErrInvalidWindow döner | passed |
| TestFreeSlots > FreeSlots kişi listeleri boşken tüm pencereyi tek boşluk olarak döner | passed |
| TestFreeSlots > FreeSlots minLen 0 ve negatif için ErrInvalidWindow döner | passed |
| TestFreeSlots > FreeSlots minLen 1 ile uzunluk 1 olan boşluğu dahil eder | passed |
| TestFreeSlots > FreeSlots minLen 300 ile örnekte len 0 ve nil hata döner | passed |
| TestFreeSlots > FreeSlots minLen'den kısa boşluğu dahil etmez | passed |
| TestFreeSlots > FreeSlots pencere dışına taşan meşguliyeti pencereye kırpar | passed |
| TestFreeSlots > FreeSlots pencereyle hiç kesişmeyen meşguliyeti yok sayar | passed |
| TestFreeSlots > FreeSlots sırasız ve çakışan meşguliyet listelerini doğru birleştirir | passed |
| TestFreeSlots > FreeSlots tam minLen uzunluğundaki boşluğu dahil eder | passed |
| TestFreeSlots > FreeSlots uygun boşluk yoksa len 0 ve nil hata döner | passed |
| TestFreeSlots > FreeSlots örnekte minLen 30 ile [540,600), [720,900) ve [960,1000) döner | passed |
| TestFreeSlots > FreeSlots örnekte minLen 60 ile [540,600) ve [720,900) döner | passed |
| TestMerge > Merge ayrık aralıkları birleştirmez | passed |
| TestMerge > Merge boş girdi için len 0 sonuç döner | passed |
| TestMerge > Merge girdi dilimini değiştirmez | passed |
| TestMerge > Merge iç içe aralığı dış aralığa birleştirir | passed |
| TestMerge > Merge sonucu başlangıca göre sıralar | passed |
| TestMerge > Merge uç uca değen aralıkları birleştirir: [1,3) ve [3,5) → [1,5) | passed |
| TestMerge > Merge çakışan aralıkları birleştirir: [1,5) ve [3,8) → [1,8) | passed |
