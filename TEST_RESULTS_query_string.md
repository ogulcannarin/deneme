# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `query_string_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsc5fee722af15).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 48 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestBool > 0, false, no, off büyük-küçük harf duyarsız false verir | passed |
| TestBool > 1, true, yes, on büyük-küçük harf duyarsız true verir | passed |
| TestBool > Bool yalnız ilk değeri kullanır | passed |
| TestBool > anahtar yoksa Bool ErrMissing verir | passed |
| TestBool > tanınmayan ya da boş değerlerde ErrNotBool verir | passed |
| TestEncode > A-Z a-z 0-9 - _ . ~ olduğu gibi yazılır | passed |
| TestEncode > anahtar ve değer birlikte kodlanır | passed |
| TestEncode > anahtarlar bayt sırasına göre alfabetik yazılır | passed |
| TestEncode > bir anahtarın değerleri sakladıkları sırayla yazılır | passed |
| TestEncode > boş değer 'anahtar=' olarak yazılır | passed |
| TestEncode > boşluk '+' olarak yazılır | passed |
| TestEncode > değer listesi boş olan anahtar hiçbir çift yazmaz | passed |
| TestEncode > diğer baytlar büyük harfli onaltılık %XX olarak yazılır | passed |
| TestEncode > nil ya da boş Values için Encode "" döndürür | passed |
| TestEncode > çok baytlı UTF-8 karakterin her baytı %XX yazılır | passed |
| TestExample > örnek ParseQuery sonucu q, tag, page ve debug değerlerini verir | passed |
| TestExample > örnek sonucun Encode çıktısı tam olarak debug=&page=2&q=go+lang&tag=a&tag=b%26c | passed |
| TestGet > Get aynı anahtarın ilk değerini döndürür | passed |
| TestGet > anahtar yoksa Get "" döndürür | passed |
| TestGet > değeri boş olan anahtarda Get "" döndürür | passed |
| TestInt > Int yalnız ilk değeri kullanır | passed |
| TestInt > anahtar yoksa Int ErrMissing verir | passed |
| TestInt > işaret ve rakam dışı değerlerde ErrNotInt verir | passed |
| TestInt > tam sayı değerleri (-5, 0, 42, -0) doğru okunur | passed |
| TestParseQuery > %XX anahtarda da çözülür | passed |
| TestParseQuery > %XX büyük ve küçük harfli onaltılık hanelerle çözülür | passed |
| TestParseQuery > '=' ile başlayan parça (anahtarsız) ErrEmptyKey verir | passed |
| TestParseQuery > '=' olmayan parçanın değeri "" dir | passed |
| TestParseQuery > '?' olmayan metin de aynen ayrıştırılır | passed |
| TestParseQuery > '[]' atıldıktan sonra anahtar boşsa ErrEmptyKey verir | passed |
| TestParseQuery > 'a=' biçimindeki değer boş dizedir | passed |
| TestParseQuery > anahtar sonundaki '[]' atılır ve değerler sırasıyla tutulur | passed |
| TestParseQuery > anahtar ve değerde '+' boşluğa çevrilir | passed |
| TestParseQuery > aynı anahtarın değerleri geliş sırasıyla tutulur | passed |
| TestParseQuery > boş metin ve yalnız '?' boş Values verir ve hata yoktur | passed |
| TestParseQuery > boş parçalar atlanır ('&&', baştaki ve sondaki '&') | passed |
| TestParseQuery > eksik '%' dizisi ErrEscape verir | passed |
| TestParseQuery > farklı anahtarlar ayrı tutulur ve değerleri karışmaz | passed |
| TestParseQuery > geçersiz onaltılık hane ErrEscape verir | passed |
| TestParseQuery > kodlanmış '%5B%5D' de çözümden sonra atılır | passed |
| TestParseQuery > kodlanmış çok baytlı UTF-8 çözülür | passed |
| TestParseQuery > parça ilk '='ten bölünür; sonraki '=' değerin parçasıdır | passed |
| TestParseQuery > tek baştaki '?' atılır, ikinci '?' veriye dahil olur | passed |
| TestParseQuery > yalnız bir '[]' atılır | passed |
| TestParseQuery > çözülen baytlar geçerli UTF-8 değilse ErrEscape verir | passed |
| TestParseQuery > çözülmüş '&' ve '=' değerin parçası olur, parçalara bölünmez | passed |
| TestSentinels > ErrEscape ParseQuery'den, ErrEmptyKey ayrı bir hata olarak döner | passed |
| TestSentinels > ErrMissing, ErrNotInt, ErrNotBool birbirinden ayrıdır | passed |
