# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `fare_report_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts8013324afe3d).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 40 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestLog > Rides yalnızca verilen kartın yolculuklarını döndürür | passed |
| TestLog > bilinmeyen kart için Rides boş döner | passed |
| TestLog > dakikası önceki okutmadan küçük olan okutma ErrOrder döndürür ve kaydedilmez | passed |
| TestLog > dakikası önceki okutmayla aynı olan okutma kabul edilir | passed |
| TestLog > farklı kartların okutma sırası birbirinden bağımsızdır | passed |
| TestLog > gün sonunda açık kalan yolculuk To boş ve End -1 olur | passed |
| TestLog > ikinci okutma inistir ve yolculuğu tamamlar | passed |
| TestLog > ilk okutma binittir ve yarım yolculuk olarak görünür | passed |
| TestLog > inis binisten 181 dakika sonra ise biniş yarım kalır ve okutma yeni binistir | passed |
| TestLog > inis binisten tam 180 dakika sonra ise yolculuk tamamlanır | passed |
| TestLog > okutmalar binis ve inis sırasıyla devam eder | passed |
| TestLog > sıfır değerli Log constructor olmadan kullanılır | passed |
| TestReport > Report yalnızca verilen kartın yolculuklarını hesaplar | passed |
| TestReport > aktarma süresi 31 dakika ise indirim uygulanmaz | passed |
| TestReport > aktarma süresi tam 30 dakika ise indirim uygulanır | passed |
| TestReport > bilinmeyen binis istasyonu ErrStation döndürür | passed |
| TestReport > günlük tavan aşılınca aşan kısım alınmaz | passed |
| TestReport > indirim alan yarım yolculuk MaxFare eksi Base ile ücretlendirilir | passed |
| TestReport > indirim alan yolculuktan sonra gelen yolculuk indirim almaz | passed |
| TestReport > tamamlanmış yolculukta bilinmeyen varış istasyonu ErrStation döndürür | passed |
| TestReport > tavan doldktan sonraki yolculuk 0 ücretlenir ve satır olarak kalır | passed |
| TestReport > toplam tam günlük tavana eşitse kesinti yapılmaz | passed |
| TestReport > yarım yolculuk MaxFare ile ücretlendirilir | passed |
| TestReport > önceki yolculuk yarım ise sonraki yolculuk indirim almaz | passed |
| TestReport > örnek: 1 den 3 e 200, 10 dakika sonra 3 ten 1 e aktarmayla 100 | passed |
| TestZones > Base 0 ErrTariff döndürür | passed |
| TestZones > Base 1 kabul edilir | passed |
| TestZones > DailyCap 0 ErrTariff döndürür | passed |
| TestZones > DailyCap 1 kabul edilir | passed |
| TestZones > MaxFare en uç bölgeler arası en yüksek ücrettir | passed |
| TestZones > PerZone -1 ErrTariff döndürür | passed |
| TestZones > PerZone 0 kabul edilir ve her ücret Base olur | passed |
| TestZones > aynı bölgedeki istasyonlar arası ücret Base'dir | passed |
| TestZones > aynı istasyon içi ücret Base'dir | passed |
| TestZones > bilinmeyen başlangıç istasyonu ErrStation döndürür | passed |
| TestZones > bilinmeyen varış istasyonu ErrStation döndürür | passed |
| TestZones > boş istasyon haritası ErrTariff döndürür | passed |
| TestZones > farklı bölgeler arası ücret Base + PerZone × bölge farkıdır | passed |
| TestZones > tüm istasyonlar tek bölgedeyse MaxFare Base'dir | passed |
| TestZones > ücret yön değiştirince aynıdır | passed |
