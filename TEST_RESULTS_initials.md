# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `initials_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsaba675a6b0f4).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestInitials > Initials doğrudan çağrıldığında ahmet can yılmaz için ACY döndürür | passed |
| TestInitials > ahmet can yılmaz girişi ACY döndürür | passed |
| TestInitials > baş harf ı ise Türkçe kurallarla I olur: ırmak -> I | passed |
| TestInitials > baş harfler kelimelerin girişteki sırasıyla birleştirilir: zeynep ali -> ZA | passed |
| TestInitials > baştaki ve sondaki boşluklar baş harf üretmez: " ahmet can yılmaz " -> ACY | passed |
| TestInitials > boş metin için Initials boş string "" döndürür | passed |
| TestInitials > ilknur öztürk girişi İÖ döndürür (i -> İ, ö -> Ö) | passed |
| TestInitials > kelimeler arasında birden çok boşluk olsa da her kelimenin baş harfi bir kez alınır: ahmet can yılmaz ->  | passed |
| TestInitials > tek harfli kelimeler de birer baş harf üretir: a b c -> ABC | passed |
| TestInitials > tek kelime için yalnız o kelimenin baş harfi büyük harfle döner: irem -> İ | passed |
| TestInitials > yalnız boşluklardan oluşan metin için Initials boş string "" döndürür | passed |
| TestInitials > zaten büyük harfle başlayan kelimeler aynı büyük harfi verir: Ahmet Can -> AC | passed |
| TestInitials > zaten büyük İ ile başlayan kelime İ döndürür: İsmail -> İ | passed |
| TestInitials > ç ve ö baş harfleri Ç ve Ö olur: çiğdem özkan -> ÇÖ | passed |
| TestInitials > ü, ğ ve ş baş harfleri Ü, Ğ ve Ş olur: güneş ünal şule -> GÜŞ | passed |
| TestInitials > ğ baş harfi Ğ olur: ğaffar -> Ğ | passed |
| TestInitials > ışıl çelik girişi IÇ döndürür (ı -> I, ç -> Ç) | passed |
