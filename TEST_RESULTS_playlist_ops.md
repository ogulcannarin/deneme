# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `playlist_ops_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts2328fb96e37d).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 49 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestFirstWithin > FirstWithin boş listede boş liste döndürür | passed |
| TestFirstWithin > FirstWithin bütçe 0 iken hiç şarkı almaz | passed |
| TestFirstWithin > FirstWithin dönen listeye eklenen şarkı orijinal listeyi etkilemez | passed |
| TestFirstWithin > FirstWithin ilk sığmayan şarkıda durur ve sonraki sığan şarkıları almaz | passed |
| TestFirstWithin > FirstWithin ilk şarkı bütçeyi aşıyorsa boş liste döndürür | passed |
| TestFirstWithin > FirstWithin orijinal listeyi değiştirmez | passed |
| TestFirstWithin > FirstWithin saniye birimini Song.Seconds ile aynı kabul eder | passed |
| TestFirstWithin > FirstWithin sonucun TotalLength değeri bütçeyi aşmaz | passed |
| TestFirstWithin > FirstWithin sonuç orijinal sıradaki şarkıların başlangıç parçasıdır | passed |
| TestFirstWithin > FirstWithin tek şarkı tam bütçeye eşitken o şarkıyı alır | passed |
| TestFirstWithin > FirstWithin toplam tam bütçeye eşitken tüm şarkıları alır | passed |
| TestPlaylist > Add aynı başlık ve sanatçıya sahip şarkıda ErrDuplicateSong döndürür | passed |
| TestPlaylist > Add aynı başlıklı ama farklı sanatçılı şarkıya izin verir | passed |
| TestPlaylist > Add listeye şarkıyı sona ekler | passed |
| TestPlaylist > Add yinelenen şarkı hatasında liste değişmez | passed |
| TestPlaylist > Insert aynı başlık ve sanatçılı şarkıda ErrDuplicateSong döndürür ve liste değişmez | passed |
| TestPlaylist > Insert aynı başlıklı ama farklı sanatçılı şarkıyı kabul eder | passed |
| TestPlaylist > Insert boş listede i=0 ile şarkıyı ekler | passed |
| TestPlaylist > Insert i listedeki uzunluğa eşitken şarkıyı sona ekler | passed |
| TestPlaylist > Insert i=0 şarkıyı listenin başına koyar ve diğerlerini kaydırır | passed |
| TestPlaylist > Insert negatif i için ErrBadIndex döndürür ve liste değişmez | passed |
| TestPlaylist > Insert ortadaki i konumuna şarkıyı koyar ve sonrakileri kaydırır | passed |
| TestPlaylist > Insert uzunluktan bir fazla i için ErrBadIndex döndürür ve liste değişmez | passed |
| TestPlaylist > Move boş listede ErrBadIndex döndürür | passed |
| TestPlaylist > Move from ve to geçersizken ErrBadIndex döndürür ve liste değişmez | passed |
| TestPlaylist > Move son konuma geçerli sınır değeri olarak kabul edilir | passed |
| TestPlaylist > Move sondaki şarkıyı başa taşıyabilir | passed |
| TestPlaylist > Move yalnızca from geçersizken ErrBadIndex döndürür ve liste değişmez | passed |
| TestPlaylist > Move yalnızca to geçersizken ErrBadIndex döndürür ve liste değişmez | passed |
| TestPlaylist > Move şarkıyı from konumundan to konumuna taşır | passed |
| TestPlaylist > NewPlaylist boş liste döndürür | passed |
| TestPlaylist > Remove aynı başlıklı tüm şarkıları çıkarır ve kalanların sırasını korur | passed |
| TestPlaylist > Remove başlığa sahip ilk şarkıyı çıkarır | passed |
| TestPlaylist > Remove hata durumunda listeyi değiştirmez | passed |
| TestPlaylist > Remove olmayan başlıkta ErrSongNotFound döndürür | passed |
| TestPlaylist > Titles boş listede boş dilim döndürür | passed |
| TestPlaylist > Titles listedeki başlıkları sıra ile döndürür | passed |
| TestPlaylist > TotalLength toplamı 3599 saniye iken "59:59" döndürür | passed |
| TestPlaylist > TotalLength toplamı 3600 saniye iken "1:00:00" döndürür | passed |
| TestPlaylist > TotalLength toplamı 3723 saniye iken "1:02:03" döndürür | passed |
| TestPlaylist > TotalLength toplamı 750 saniye iken "12:30" döndürür | passed |
| TestSong > Length 1 saniye için "0:01" döndürür | passed |
| TestSong > Length 185 saniye için "3:05" döndürür | passed |
| TestSong > Length 60 saniye için "1:00" döndürür | passed |
| TestSong > NewSong başlık boşken ErrBadSong döndürür | passed |
| TestSong > NewSong geçerli girdiyle Title, Artist ve Seconds alanlarını argümanlara eşitler | passed |
| TestSong > NewSong sanatçı boşken ErrBadSong döndürür | passed |
| TestSong > NewSong saniye 0 iken ErrBadSong döndürür | passed |
| TestSong > NewSong saniye 1 iken hata vermeden şarkıyı kabul eder | passed |
