# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `coat_check_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsc809935ca002).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCoatCheck > Basarisiz Leave Free degerini degistirmez | passed |
| TestCoatCheck > Basarisiz PickUp durumu degistirmez: Free ayni kalir | passed |
| TestCoatCheck > Bos askidan PickUp product.ErrEmptyHook hatasi dondurur | passed |
| TestCoatCheck > Bos garderopta Leave en kucuk numarayi (1) ve nil hatayi dondurur | passed |
| TestCoatCheck > Dolu garderopta PickUp sonrasi Leave yeniden basarili olur | passed |
| TestCoatCheck > Farkli sahipler dogru askilarda: PickUp(2) b, PickUp(1) a dondurur | passed |
| TestCoatCheck > Leave her seferinde en kucuk bos numarayi verir: 1, 2, 3 sirayla | passed |
| TestCoatCheck > Leave her zaman en kucuk bos numarayi secer: 3 ve 1 bosaltilinca sonraki Leave 1, sonra 3 verir | passed |
| TestCoatCheck > NewCoatCheck(1) tek askili garderop: ikinci Leave product.ErrFull hatasi verir | passed |
| TestCoatCheck > NewCoatCheck(3) icin PickUp(4) product.ErrNoSuchHook hatasi dondurur | passed |
| TestCoatCheck > NewCoatCheck(3) ile yeni garderopta Free() 3 dondurur | passed |
| TestCoatCheck > NewCoatCheck(4) ve iki Leave sonrasi Free kalan bos askilari (2) dondurur | passed |
| TestCoatCheck > PickUp askiyi bosaltir: ayni numarayi ikinci kez almak product.ErrEmptyHook verir | passed |
| TestCoatCheck > PickUp ile bosalan askiyi sonraki Leave yeniden kullanir | passed |
| TestCoatCheck > PickUp sonrasi Free bosalan askiyla birlikte artar: 4 askida 2 dolu iken 1 bosalinca 3 | passed |
| TestCoatCheck > PickUp(0) ve PickUp(-1) product.ErrNoSuchHook hatasi dondurur | passed |
| TestCoatCheck > PickUp(hooks) gecerli son askidir: bosken ErrEmptyHook, doluyken sahibini dondurur | passed |
| TestCoatCheck > PickUp, askidaki sahibi (ann) geri verir ve nil hata dondurur | passed |
| TestCoatCheck > Tum askilar doluyken Free 0 dondurur | passed |
| TestCoatCheck > Tum askilar doluyken Leave product.ErrFull hatasi dondurur | passed |
