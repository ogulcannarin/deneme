# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `redirect_api_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsd67f30ffd39b).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 45 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestHandleRedirect > DELETE 200 ve {deleted: kod} gövdesi döner, kod silinir | passed |
| TestHandleRedirect > DELETE bilinmeyen kod 404 ve error alanı döner | passed |
| TestHandleRedirect > DELETE sonrası stats 404 ve error alanı döner | passed |
| TestHandleRedirect > GET bilinmeyen kod 404 ve error alanı döner | passed |
| TestHandleRedirect > GET ile bir tıklama sayılır | passed |
| TestHandleRedirect > GET kod 302 ve location adresi döner | passed |
| TestHandleRedirect > POST geçersiz adresle 400 döner | passed |
| TestHandleRedirect > POST geçersiz kodla 400 döner | passed |
| TestHandleRedirect > POST kod verilince 201 ve verilen kod döner | passed |
| TestHandleRedirect > POST kod verilmezse 201 ve lnk1 döner | passed |
| TestHandleRedirect > POST kullanımdaki kodla 400 döner | passed |
| TestHandleRedirect > POST url eksikken 400 ve metin dolu error alanı döner | passed |
| TestHandleRedirect > stats 200, url ve int hits döner | passed |
| TestHandleRedirect > stats bilinmeyen kod 404 döner | passed |
| TestHandleRedirect > stats bir tıklamadan sonra hits 1 döner ve tıklamayı artırmaz | passed |
| TestHandleRedirect > stats gövdesi tam olarak code, url ve hits anahtarlarını taşır | passed |
| TestHandleRedirect > stats tıklamayı saymaz | passed |
| TestHandleRedirect > tanımsız yöntem ve yollar 404 döner ve hata metni taşır | passed |
| TestResolveHitsURLRemove > Hits iki tıklamadan sonra 2 döner ve çağrı sayıyı değiştirmez | passed |
| TestResolveHitsURLRemove > Remove kodu siler | passed |
| TestResolveHitsURLRemove > Remove sonrası Resolve ErrCodeNotFound verir | passed |
| TestResolveHitsURLRemove > Resolve her çağrıda tıklamayı 1 artırır | passed |
| TestResolveHitsURLRemove > Resolve saklanan adresi döndürür | passed |
| TestResolveHitsURLRemove > URL saklanan adresi döndürür ve tıklamayı artırmaz | passed |
| TestResolveHitsURLRemove > bilinmeyen kod için Hits ErrCodeNotFound verir | passed |
| TestResolveHitsURLRemove > bilinmeyen kod için Remove ErrCodeNotFound verir | passed |
| TestResolveHitsURLRemove > bilinmeyen kod için Resolve ErrCodeNotFound verir | passed |
| TestResolveHitsURLRemove > bilinmeyen kod için URL ErrCodeNotFound verir | passed |
| TestResolveHitsURLRemove > yeni kodun tıklama sayısı 0 döner | passed |
| TestShorten > 12 karakterlik kod kabul edilir | passed |
| TestShorten > 13 karakterlik kod ErrBadLink verir | passed |
| TestShorten > 2 karakterlik kod ErrBadLink verir | passed |
| TestShorten > 3 karakterlik kod kabul edilir | passed |
| TestShorten > alt çizgi içeren kod ErrBadLink verir | passed |
| TestShorten > boş adres ErrBadLink verir | passed |
| TestShorten > boş kod verilince lnk1 üretilir | passed |
| TestShorten > boş kod verilince sırayla lnk2 ve lnk3 üretilir | passed |
| TestShorten > büyük harf içeren kod ErrBadLink verir | passed |
| TestShorten > elle verilen lnk1 atlanarak boş kod lnk2 üretir | passed |
| TestShorten > http ile başlayan adres kabul edilir ve kodu döner | passed |
| TestShorten > http veya https ile başlamayan adres ErrBadLink verir | passed |
| TestShorten > https ile başlayan adres kabul edilir | passed |
| TestShorten > kullanımdaki kod ErrBadLink verir | passed |
| TestShorten > tire içeren kod ErrBadLink verir | passed |
| TestShorten > yalnız rakamlardan oluşan kod kabul edilir (090) | passed |
