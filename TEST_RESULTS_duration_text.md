# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `duration_text.test.ts`, the acceptance suite the task owner approved before any code was written (ts2f8210a314f6).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| formatDuration > 0 saniye '0 sn' yazar | passed |
| formatDuration > 1 saniye '1 sn' yazar | passed |
| formatDuration > 3599 saniye '59 dk 59 sn' yazar; dakika ve saniye 59 değerini alabilir | passed |
| formatDuration > 3600 saniye sıfır olan dakika ve saniye parçalarını atlayıp '1 sa' yazar | passed |
| formatDuration > 360000 saniye '100 sa' yazar; saat sayısı sınırsız artar | passed |
| formatDuration > 3601 saniye, dakika değeri sıfır olduğu için '1 sa 1 sn' yazar | passed |
| formatDuration > 3660 saniye '1 sa 1 dk' yazar, sıfır saniye parçası atlanır | passed |
| formatDuration > 3661 saniye '1 sa 1 dk 1 sn' yazar | passed |
| formatDuration > 60 saniye sıfır olan saniye parçasını atlayıp '1 dk' yazar | passed |
| formatDuration > 61 saniye sıfır olan saat parçasını atlayıp '1 dk 1 sn' yazar | passed |
| formatDuration > 7200 saniye '2 sa' yazar | passed |
| formatDuration > 7503 saniye '2 sa 5 dk 3 sn' yazar; parçalar saat, dakika, saniye sırasıyla, aralarında tek boşlukla | passed |
| formatDuration > 86400 saniye gün birimi kullanmadan '24 sa' yazar | passed |
| formatDuration > 90000 saniye '25 sa' yazar; saat sayısı 24'ü geçebilir | passed |
| formatDuration > 90061 saniye '25 sa 1 dk 1 sn' yazar | passed |
| formatDuration > formatDuration sayı alır ve sonucu string olarak döndürür | passed |
