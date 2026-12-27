# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `is_gunu_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts4a43bc6a3bed).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestAddBusinessDays > Art arda tatiller atlanır: 2024-01-02 + 2, tatiller 2024-01-03 ve 2024-01-04 ise 2024-01-08 | passed |
| TestAddBusinessDays > Artık olmayan yılda Şubat 28'den sonraki iş günü 1 Mart'tır: 2023-02-28 + 1 = 2023-03-01 | passed |
| TestAddBusinessDays > Artık yıl Şubat 29'u sayar: 2024-02-28 + 2 = 2024-03-01 | passed |
| TestAddBusinessDays > Cuma tarihinden 1 iş günü sonra Pazartesi gelir: 2024-01-05 + 1 = 2024-01-08 | passed |
| TestAddBusinessDays > Geçersiz ay (2024-13-01) ErrInvalidDate hatası verir | passed |
| TestAddBusinessDays > Geçersiz başlangıç tarihi (2024-1-5) ErrInvalidDate hatası verir | passed |
| TestAddBusinessDays > Geçersiz tatil tarihi (bad) ErrInvalidDate hatası verir | passed |
| TestAddBusinessDays > Hafta sonu atlanır: 2024-01-04 + 5 iş günü = 2024-01-11 | passed |
| TestAddBusinessDays > Hafta sonu ile birleşen tatiller atlanır: 2024-01-05 + 1, tatil 2024-01-08 ise 2024-01-09 | passed |
| TestAddBusinessDays > Hafta sonuna denk gelen tatil sonucu değiştirmez: 2024-01-04 + 1, tatil 2024-01-06 ise 2024-01-05 | passed |
| TestAddBusinessDays > Pazartesi tarihinden 5 iş günü sonra Pazartesi gelir: 2024-01-01 + 5 = 2024-01-08 | passed |
| TestAddBusinessDays > Takvimde olmayan gün (2024-02-30) ErrInvalidDate hatası verir | passed |
| TestAddBusinessDays > Tatil günü iş günü sayılmaz: 2024-01-03 + 1, tatil 2024-01-04 ise 2024-01-05 | passed |
| TestAddBusinessDays > Yıl sonunu geçer ve tatil verilmemişse 1 Ocak iş günüdür: 2023-12-29 + 1 = 2024-01-01 | passed |
| TestAddBusinessDays > Çarşamba tarihinden 1 iş günü sonra Perşembe gelir: 2024-01-03 + 1 = 2024-01-04 | passed |
| TestBusinessDaysBetween > 2024 yılının tamamı (2024-01-01 hariç, 2024-12-31 dahil) 261 iş günüdür | passed |
| TestBusinessDaysBetween > 2024-01-01 ile 2024-01-07 arası 4 iş günüdür | passed |
| TestBusinessDaysBetween > Aynı tarih arasında 0 iş günüdür | passed |
| TestBusinessDaysBetween > Başlangıç hariç, bitiş dahil: 2024-01-03 ile 2024-01-04 arası 1 iş günüdür | passed |
| TestBusinessDaysBetween > Bitiş günü tatilse sayılmaz: 2024-01-01 ile 2024-01-05 arası, tatil 2024-01-05 ile 3 iş günüdü | passed |
| TestBusinessDaysBetween > Cumartesi ve Pazar sayılmaz: 2024-01-05 ile 2024-01-08 arası 1 iş günüdür | passed |
| TestBusinessDaysBetween > Geçersiz bitiş tarihi (2024-01-5) ErrInvalidDate hatası verir | passed |
| TestBusinessDaysBetween > Geçersiz tatil tarihi (2024-02-30) ErrInvalidDate hatası verir | passed |
| TestBusinessDaysBetween > Tatil bitişten önce ise sayılmaz: 2024-01-01 ile 2024-01-07 arası, tatil 2024-01-03 ile 3 iş g | passed |
| TestBusinessDaysBetween > Tatilli AddBusinessDays sonucu BusinessDaysBetween ile geri ölçülür: n=1..10 için değer n'dir | passed |
