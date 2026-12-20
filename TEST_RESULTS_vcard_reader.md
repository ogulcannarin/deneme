# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `vcard_reader_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts4465a377cf9a).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 35 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestFolding > 75 bayta tam sığan satır bölünmez | passed |
| TestFolding > 75 baytı aşan satır CRLF ve bir boşlukla bölünür | passed |
| TestFolding > UTF-8 çok baytlı karakter bölünmez | passed |
| TestFolding > uzun satırların hiçbiri 75 baytı geçmez ve okuma aynı değeri verir | passed |
| TestReadCardErrors > FN'siz kart ErrFormat verir | passed |
| TestReadCardErrors > değeri boş FN ile kart ErrFormat verir | passed |
| TestReadCardErrors > eksik END ErrFormat verir | passed |
| TestReadCardErrors > iki noktası olmayan satır ErrFormat verir | passed |
| TestReadCardErrors > iç içe BEGIN ErrFormat verir | passed |
| TestReadCardErrors > kart dışındaki satır ErrFormat verir | passed |
| TestReadCardErrors > tek başına END:VCARD satırı ErrFormat verir | passed |
| TestReadCards > BDAY değeri kaçış çözülmeden olduğu gibi alınır | passed |
| TestReadCards > CRLF ve LF satır sonları aynı kartı verir | passed |
| TestReadCards > FN Name, BDAY Birthday ve NOTE Note alanlarına yazılır | passed |
| TestReadCards > FN ve NOTE değerlerinde \n satır sonu, \, virgül, \; noktalı virgül, \\ ters bölü olur | passed |
| TestReadCards > TEL ve EMAIL değerleri sırayla Phones ve Emails listesine eklenir | passed |
| TestReadCards > TYPE parametresi yoksa Kind boştur | passed |
| TestReadCards > TYPE virgüle kadarki ilk değerle küçük harfli olarak Kind olur | passed |
| TestReadCards > ad ve parametre adları büyük ve küçük harf fark etmeden eşleşir | passed |
| TestReadCards > birden fazla kart sırasıyla döndürülür | passed |
| TestReadCards > boş metin hata değildir ve kart döndürmez | passed |
| TestReadCards > boş satırlar atlanır ve hata değildir | passed |
| TestReadCards > boşlukla başlayan satır öncekinin devamıdır ve yalnız ilk boşluk atılır | passed |
| TestReadCards > değerdeki ikinci iki nokta içeriğin parçasıdır | passed |
| TestReadCards > item1.TEL gibi grup önekleri noktaya kadar atılır | passed |
| TestReadCards > sekmeyle başlayan satır da öncekinin devamıdır | passed |
| TestReadCards > tanınmayan özellikler VERSION ve ADR yok sayılır | passed |
| TestReadCards > çift tırnak içindeki iki nokta ve noktalı virgül ayırıcı sayılmaz | passed |
| TestRoundTrip > WriteCard çıktısı ReadCards ile aynı kartı verir | passed |
| TestWriteCard > FN ve NOTE değerleri virgül, noktalı virgül, ters bölü ve satır sonu için kaçışlanır | passed |
| TestWriteCard > boş BDAY ve NOTE alanları yazılmaz | passed |
| TestWriteCard > minimal kart BEGIN, VERSION, FN, END satırlarını CRLF ile yazar | passed |
| TestWriteCard > numarası boş telefon ve adresi boş e-posta atlanır | passed |
| TestWriteCard > tam kart satırları BEGIN, VERSION, FN, TEL, EMAIL, BDAY, NOTE, END sırasında yazılır | passed |
| TestWriteCard > türü boş telefon TEL:<numara>, türlü telefon TEL;TYPE=<tür>:<numara> olarak yazılır | passed |
