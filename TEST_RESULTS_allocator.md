# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `allocator_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsbbd25c51b11e).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestAllocBasics > Alloc istenen boyda blok ayırır ve ayırmadan sonra kalan en büyük boş blok küçülür | passed |
| TestAllocBasics > Alloc tam bölge boyutunda blok ayırabilir ve bölge dolunca sonraki Alloc ErrNoSpace döner | passed |
| TestAllocBasics > Boş alan tam istenen boyda olduğunda Alloc başarılı olur | passed |
| TestAllocBasics > Offset canlı bloğun bölge başına göre uzaklığını verir | passed |
| TestAllocBasics > Yeni ayırıcı tüm bölgeyi tek boş blok olarak sunar: LargestFree kapasiteye eşittir | passed |
| TestErrors > Free aynı handle'ı ikinci kez çağırınca ErrInvalidHandle döner | passed |
| TestErrors > Free geçersiz bir handle için ErrInvalidHandle döner | passed |
| TestErrors > Yer toplam olarak da yetmiyorsa Alloc ErrNoSpace döner ve ayırıcı durumu değişmez | passed |
| TestFreeReuse > Aralarında dolu blok kalan boş bloklar birleşmez | passed |
| TestFreeReuse > Free bloğu serbest bırakır ve alanı geri kazandırır | passed |
| TestFreeReuse > Free ile boşalan alan sonraki Alloc çağrısında yeniden kullanılır | passed |
| TestFreeReuse > Yan yana boş bloklar Free sonrası birleşir ve birleşik alan tek blok olarak ayrılabilir | passed |
| TestRandomized > Canlı bloklar hiç üst üste binmez ve hiçbiri bölge dışına taşmaz (rastgele işlem dizisi) | passed |
| TestShifting > Kaydırmadan sonra canlı handle'lar geçerli kalır ve Offset güncel konumu verir | passed |
| TestShifting > Parçalanma nedeniyle yer yoksa dolu bloklar kaydırılır ve Alloc başarılı olur | passed |
