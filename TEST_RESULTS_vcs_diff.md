# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `vcs_diff.test.ts`, the acceptance suite the task owner approved before any code was written (ts22a572efe914).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 84 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| History > History dışarıdan verilen commit nesnesi değişince saklanan commit değişmez | passed |
| History > add edilen commit get ile aynen alınır | passed |
| History > ancestors kendisini ve bütün atalarını çocuktan önce gelecek şekilde verir | passed |
| History > ancestors seçim varken zamanı büyük olanı, eşit zamanda kimliği küçük olanı önce verir | passed |
| History > bilinmeyen ebeveynli commit eklenirse NotFoundError fırlatır | passed |
| History > bilinmeyen kimlik için get NotFoundError fırlatır | passed |
| History > isAncestor atayı torun için true, tersini false döndürür | passed |
| History > isAncestor kendisi için true, ilişkisiz commit için false döner | passed |
| History > mergeBases başka bir ortak atanın atası olan ortak ataları dışarıda bırakır | passed |
| History > mergeBases iki ortak kökü artan sırada döndürür | passed |
| History > var olan kimlikle add Error fırlatır | passed |
| ObjectStore > aynı içerik iki kez saklanınca aynı kimlik döner ve blob sayısı artmaz | passed |
| ObjectStore > aynı özetli farklı içerik kimliğine -1 eki alır ve eski içerik bozulmaz | passed |
| ObjectStore > bilinmeyen blob kimliği için getBlob NotFoundError fırlatır | passed |
| ObjectStore > blobCount farklı içerikleri sayar | passed |
| ObjectStore > putBlob kimliği içeriğin hashText değeridir ve getBlob içeriği aynen döndürür | passed |
| Repository > 5000 commitlik geçmişte log yığın taşması olmadan tüm atalarını verir | passed |
| Repository > abortMerge çalışma alanını birleştirmeden önceki haline döndürür | passed |
| Repository > ayrılmış dallar çakışmazsa iki ebeveynli Merge dal commit atılır | passed |
| Repository > birleştirme sürerken checkout ve merge RepoError fırlatır | passed |
| Repository > birleştirme yokken abortMerge RepoError fırlatır | passed |
| Repository > biz karşı dalın atasıysak merge fast-forward yapar ve dalı ilerletir | passed |
| Repository > boş ya da yalnız boşluktan oluşan mesajla commit RepoError fırlatır | passed |
| Repository > branch adı yalnız küçük harf, rakam ve tireden oluşur; 0 ve a-1 kabul edilir | passed |
| Repository > branch geçerli committe yeni dal açar ve branches sıralı döner | passed |
| Repository > branch geçersiz ya da var olan ad için RepoError fırlatır | passed |
| Repository > checkout bilinmeyen dal için NotFoundError fırlatır | passed |
| Repository > checkout dalı değiştirir ve çalışma alanını o commit e getirir | passed |
| Repository > checkout kaydedilmemiş değişiklik varken RepoError fırlatır | passed |
| Repository > commit kimlik döndürür ve head o kimliği gösterir | passed |
| Repository > commit sonrası status değişen, eklenen ve silinen yolları sıralı verir | passed |
| Repository > commit yokken branch RepoError fırlatır | passed |
| Repository > commit yokken merge RepoError fırlatır | passed |
| Repository > commit öncesi status bütün dosyaları added olarak listeler | passed |
| Repository > değişiklik yokken commit RepoError fırlatır | passed |
| Repository > geçersiz yollar write, read ve remove için RepoError fırlatır | passed |
| Repository > ilk commit geri alınınca ebeveyn boş dosya kümesi sayılır ve depo boş kalır | passed |
| Repository > karşı dal bizim atamızsa merge up-to-date döner ve dal değişmez | passed |
| Repository > log geçerli commit ve atalarını yeniden yeniye commit sırasıyla döndürür | passed |
| Repository > merge kaydedilmemiş değişiklik varken RepoError fırlatır | passed |
| Repository > olmayan dosyayı okumak ya da silmek NotFoundError fırlatır | passed |
| Repository > revert değişikliği geri alır ve Revert kimlik mesajlı commit atar | passed |
| Repository > revert iki ebeveynli commit için RepoError fırlatır | passed |
| Repository > revert kaydedilmemiş değişiklik varken RepoError fırlatır | passed |
| Repository > revert sonucu mevcut commit ile aynıysa RepoError fırlatır | passed |
| Repository > revert çakışırsa hiçbir şey değişmez ve conflict döner | passed |
| Repository > show commit teki dosya içeriğini verir; bilinmeyen commit ya da dosya NotFoundError fırlatır | passed |
| Repository > write ile yazılan dosya read ile okunur ve list yolları artan sırada verir | passed |
| Repository > yeni depo main dalında ve commit yokken başlar | passed |
| Repository > çakışma varsa commit atılmaz, işaretli dosya yazılır ve birleştirme sürer | passed |
| Repository > çakışma çözülüp dosya son commit ile aynı olunca commit yine birleştirmeyi bitirir | passed |
| Repository > çakışmalı birleştirme işaretlerle birlikte commit ile iki ebeveynle biter | passed |
| applyOps > applyOps diffLines çıktısını uygulayıp ikinci metni yeniden üretir | passed |
| applyOps > applyOps eşleşmeyen same satırında PatchError fırlatır | passed |
| applyOps > applyOps metinde kalan fazla içerik varsa PatchError fırlatır | passed |
| applyOps > üç bin satırlık iki dosyanın farkı hesaplanır ve uygulanınca ikinci dosya çıkar | passed |
| hashText > hashText a harfi için e40c292c döndürür | passed |
| hashText > hashText boş metin için 811c9dc5 döndürür | passed |
| hashText > hashText her zaman küçük harfli 8 haneli onaltılık metin döndürür | passed |
| hashText > hashText metni UTF-8 baytlarıyla FNV-1a özetler (é ve emoji için) | passed |
| mergeFiles > bir taraf sildi öbürü değiştirdiyse değişen içerik kalır ve yol conflicts listesine girer | passed |
| mergeFiles > iki tarafta değişen dosyada mergeText kullanılır ve çakışmayan değişiklikler birleşir | passed |
| mergeFiles > iki tarafın aynı içerikle eklediği dosya çakışmaz | passed |
| mergeFiles > iki tarafın da sildiği dosya sonuçta yoktur ve çakışma değildir | passed |
| mergeFiles > iki tarafın farklı içerikle eklediği dosyada base boş sayılır, işaretler yazılır ve yol conflicts listesine | passed |
| mergeFiles > yalnız bir tarafın eklediği dosya o taraftan alınır | passed |
| mergeFiles > yalnız bir tarafın sildiği dosya sonuçta yoktur | passed |
| mergeFiles > çakışan dosya yolları artan sıralı listelenir | passed |
| mergeText > aynı satırdaki farklı değişiklik <<<<<<< ours ile başlayan işaretlerle yazılır ve bir çakışma sayılır | passed |
| mergeText > base ile aynı üç metin birleşince metin değişmez ve çakışma olmaz | passed |
| mergeText > base satırıyla ayrılan iki farklı değişiklik çakışmadan birleşir | passed |
| mergeText > birbirine değen farklı değişiklikler çakışma sayılır ve işaretler kendi satırlarında biter | passed |
| mergeText > iki tarafın aynı değişikliği bir kez alınır ve çakışma olmaz | passed |
| mergeText > işaretten önceki satır newline ile bitmiyorsa araya newline eklenir | passed |
| mergeText > yalnız bizim değiştirdiğimiz bölge bizden alınır ve çakışma olmaz | passed |
| mergeText > yalnız onların değiştirdiği bölge onlardan alınır ve çakışma olmaz | passed |
| splitLines ve diffLines > aynı iki metnin farkı yalnız same satırlarından oluşur | passed |
| splitLines ve diffLines > boş metinden eklenen satırlar add olarak döner | passed |
| splitLines ve diffLines > değişen satırda önce del, sonra add gelir | passed |
| splitLines ve diffLines > diffLines ekleme ve silme toplamı en az olan farkı verir | passed |
| splitLines ve diffLines > splitLines boş metin için boş liste döndürür | passed |
| splitLines ve diffLines > splitLines parçaları birleşince metin aynen çıkar ve carriage return satır parçasında kalır | passed |
| splitLines ve diffLines > splitLines parçaları newline ile bitirir, son parça newline içermeyebilir | passed |
| splitLines ve diffLines > tekrarlayan satırlarda diffLines en küçük farkı bulur | passed |
