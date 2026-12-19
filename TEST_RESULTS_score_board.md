# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `score_board.test.ts`, the acceptance suite the task owner approved before any code was written (tsdb190b4b915c).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| best > skoru olmayan oyuncu için best null döner | passed |
| board izolasyonu ve reset > farklı board'lardaki veriler birbirinden bağımsızdır | passed |
| board izolasyonu ve reset > reset bu board'un tüm skorlarını siler | passed |
| board izolasyonu ve reset > reset yalnız kendi board'unun skorlarını siler, diğer board'a dokunmaz | passed |
| close > close örneğin açtığı veritabanı bağlantılarını kapatır | passed |
| modul ve kurulum > başka bir örnek tabloyu oluşturduktan sonra yeni örnekte init hata vermeden çalışır | passed |
| modul ve kurulum > init tabloları oluşturur ve birden fazla kez çağrılabilir | passed |
| modul ve kurulum > kurucuya verilen veritabanı adresi pg ile kullanılır: örnek init, submit ve best ile çalışır | passed |
| modul ve kurulum > score_board modülü ScoreBoard sınıfını dışa aktarır ve örnek oluşturulabilir | passed |
| rankOf > rankOf top ile aynı yarışma sıralamasını döner | passed |
| rankOf > skoru olmayan oyuncu için rankOf null döner | passed |
| remove > silinen oyuncu için remove true döner ve oyuncu artık skorsuz olur | passed |
| remove > skoru olmayan oyuncu için remove false döner | passed |
| submit > 0 geçerli bir skordur ve kabul edilir | passed |
| submit > Infinity skor RangeError ile reddedilir | passed |
| submit > NaN skor RangeError ile reddedilir | passed |
| submit > bir örnekte yapılan gönderim diğer örnekte görünür | passed |
| submit > boş ('') oyuncu adı RangeError ile reddedilir | passed |
| submit > düşük skor false döner ve saklanan skor değişmez | passed |
| submit > eşit skor false döner ve saklanan skor değişmez | passed |
| submit > iki örnekten aynı anda gelen gönderimlerde saklanan skor gönderilenlerin en büyüğüdür | passed |
| submit > ilk skor true döner ve best ile okunur | passed |
| submit > negatif skor RangeError ile reddedilir | passed |
| submit > ondalıklı skor RangeError ile reddedilir | passed |
| submit > reddedilen gönderim hiçbir kayıt oluşturmaz | passed |
| submit > sayı olmayan skor RangeError ile reddedilir | passed |
| submit > tek örnekte eşzamanlı çok sayıda gönderimde saklanan skor en büyüktür | passed |
| submit > önceki skordan kesin büyük skor true döner ve best yeni skoru verir | passed |
| top > eşit en yüksek skorlar aynı rank alır ve sonraki rank atlanır | passed |
| top > eşit skorda önce o skora daha önce ulaşan oyuncu gelir | passed |
| top > eşit skorda önce ulaşan ters kayıt sırasında da önce gelir | passed |
| top > eşit skorlu kayıtlar kayıt sırasına göre sıralanır: aynı milisaniyede gelen iki gönderim doğru sıralanır | passed |
| top > skorunu sonradan yükselten oyuncu o skora daha geç ulaşmış sayılır | passed |
| top > top rank yarışma sıralamasıdır: 10, 8, 8, 5 skorları 1, 2, 2, 4 rank alır | passed |
| top > top(1) yalnız en yüksek skorlu kaydı döner | passed |
| top > top(n) en fazla n kayıt döner ve skor yüksekten düşüğe sıralanır | passed |
| top > top(n) n kayıttan fazla varsa hepsini döner | passed |
