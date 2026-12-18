# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_stock.test.ts`, the acceptance suite the task owner approved before any code was written (tsf940e74b8c6f).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| stok deposu > aynı örnekte eşzamanlı 20 rezervasyon stoğu eksiye düşürmez ve tam stok kadar başarılı olur | passed |
| stok deposu > aynı ürün birden çok satırdaysa miktarlar toplanır ve toplam yetersizse false döner | passed |
| stok deposu > aynı ürünün toplamı stoğa eşitse reserve true döner ve stok toplam kadar düşer | passed |
| stok deposu > bilinmeyen ürünün stoğu getStock ile 0 döner | passed |
| stok deposu > bir örnekte yapılan rezervasyon başka örnekte getStock ile görülür | passed |
| stok deposu > boş satır listesi için reserve true döner ve stok değişmez | passed |
| stok deposu > close bağlantıları kapatır ve değer döndürmez (undefined çözülür) | passed |
| stok deposu > eşzamanlı karışık miktarlı rezervasyonlarda rezerve edilen toplam mevcut stoğu aşmaz | passed |
| stok deposu > farklı örneklerden eşzamanlı rezervasyonlar stoğu aşmaz ve eksiye düşürmez | passed |
| stok deposu > getStock miktarı sayı (number) olarak döndürür | passed |
| stok deposu > init tabloyu oluşturur, değer döndürmez ve ikinci çağrıda hata vermez | passed |
| stok deposu > qty 0 olan satır için reserve false döner ve hiçbir şey değişmez | passed |
| stok deposu > qty negatif olan satır için reserve false döner ve hiçbir şey değişmez | passed |
| stok deposu > qty tam sayı olmayan (1.5) satır için reserve false döner ve hiçbir şey değişmez | passed |
| stok deposu > reserve bilinmeyen bir ürün içeriyorsa false döner ve diğer satırların stoğu değişmez | passed |
| stok deposu > reserve bir satır yetersizse false döner ve hiçbir stok değişmez | passed |
| stok deposu > reserve istenen miktar tam stoka eşitse true döner ve stok 0 olur | passed |
| stok deposu > reserve tüm satırlar karşılanabiliyorsa hepsinin stoğunu düşer ve true döner | passed |
| stok deposu > setStock miktarı 0 yapabilir ve getStock 0 döner | passed |
| stok deposu > setStock var olan ürünün miktarını üzerine yazar | passed |
| stok deposu > setStock ürünü ekler ve getStock aynı miktarı döndürür | passed |
| stok deposu > veri bir StockStore örneğinden aynı veritabanı URL ile açılan başka örnekte görülür | passed |
