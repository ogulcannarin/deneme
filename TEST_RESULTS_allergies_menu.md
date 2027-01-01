# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `allergies_menu.test.ts`, the acceptance suite the task owner approved before any code was written (tsb0867a54bae7).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 58 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `node daycare_tracker.ts` (Node.js 24 or newer runs TypeScript directly); the tests started it the same way.

| Test | Result |
|---|---|
| alerji ve menü > Türkçe İ harfi için de büyük küçük harf farkı yok sayılır: alerji İncir, menü incir reçeli ile eşleşir | passed |
| alerji ve menü > alerji hiçbir menü yemeğinin adında geçmiyorsa sonuç boş dizi olur | passed |
| alerji ve menü > alerji kelimesi menü yemeğinin içinde geçiyorsa eşleşir ve child, allergy, menuItem döner | passed |
| alerji ve menü > alerjisi olmayan çocuk hiçbir eşleşmede görünmez | passed |
| alerji ve menü > bir çocuğun iki alerjisi ve menüde iki eşleşen yemek varsa her eşleşme için ayrı sonuç döner | passed |
| alerji ve menü > eşleşme büyük küçük harf farkını yok sayar: alerji Süt, menü süt çorbası ile eşleşir | passed |
| faturalama > aylık ücreti olmayan çocuk faturalanınca borç oluşmaz | passed |
| faturalama > bill aylık ücreti bir kez ekler; aynı ay tekrar faturalanınca borç değişmez | passed |
| faturalama > bill geçersiz ay 2026-13 ile RangeError fırlatır ve hiçbir borç eklenmez | passed |
| faturalama > farklı bir ay faturalanınca aylık ücret tekrar eklenir | passed |
| faturalama > geç alma ücreti, kapanıştan sonraki dakika sayısı çarpı dakika ücretidir ve borca eklenir | passed |
| faturalama > iki velinin borcu tektir: bir velinin ödemesi diğer velinin gördüğü borcu da azaltır | passed |
| faturalama > kapanış saatinde (18:00) alınan çocuk için geç alma ücreti 0 olur | passed |
| faturalama > kapanış saatinden bir dakika sonra (18:01) alınan çocuk için 1 dakika ücreti alınır | passed |
| faturalama > kapanış saatinden önce (17:30) alınan çocuk için geç alma ücreti 0 olur | passed |
| faturalama > kredi bir sonraki aylık ücretten düşülür: -500 kredi, 2026-04 faturası sonrası debt 1000 | passed |
| faturalama > kredi bir sonraki geç alma ücretinden düşülür: -500 kredi, 200 geç alma ücreti sonrası debt -300 | passed |
| faturalama > kısmi ödeme borcu ödenen tutar kadar azaltır (1500 borç, 500 ödeme, debt 1000) | passed |
| faturalama > pay tutarı 0 ise RangeError fırlatır ve borç değişmez | passed |
| faturalama > ödeme borca tam eşitse borç 0 olur | passed |
| faturalama > ödeme borçtan büyükse fark kredi olarak kalır ve borç negatif görünür (1500 borç, 2000 ödeme, debt -500) | passed |
| faturalama > ödeme sonrası bakiye kuruşa yuvarlanır: 4000 borçtan pay 33.335 sonrası 3966.67, ikinci ödemeden sonra 3933 | passed |
| giriş ve alış > 2028-02-29 geçerli bir tarihtir ve arrive ile kabul edilir; 2027-02-29 RangeError fırlatır | passed |
| giriş ve alış > arrive geçersiz tarihte (2026-13-01 veya 2026-02-30) RangeError fırlatır ve arrivals listesine kayıt ekl | passed |
| giriş ve alış > arrive, arrivals listesine childId, time (HH:MM, örn. 08:15) ve date (YYYY-MM-DD, örn. 2026-12-30) olara | passed |
| giriş ve alış > izinli kişi pickUp ile alırsa pickups listesine childId, collector, time (örn. 17:40) ve date (örn. 2026 | passed |
| giriş ve alış > izinli olmayan birine pickUp Error fırlatır ve pickups listesine hiçbir kayıt eklenmez | passed |
| giriş ve alış > pickUp geçersiz tarihte (2026-04-31) RangeError fırlatır ve pickups listesine kayıt eklenmez | passed |
| program > --data kayit.json verilince kayıtlar bu dosyaya yazılır ve dosyada Ali bulunur | passed |
| program > 10 TL dakika ücreti, 18:00 kapanış ve 18:20 alış için 1 numaralı velinin borcu: 200 yazar | passed |
| program > arrive tarih vermezse bugünün yerel tarihi kaydedilir: show Geliş: Ali {today} 08:15 yazar | passed |
| program > aylık ücret faturalanınca debt komutu 1 numaralı velinin borcu: 1500 yazar | passed |
| program > bill 2026-13 çıkış kodu 2 ile reddedilir; borç 0 kalır, 1 numaralı velinin borcu: 0 yazar | passed |
| program > fazla ödeme 1 numaralı velinin borcu: -500 olarak görünür, sonraki faturadan düşülür ve 1 numaralı velinin bor | passed |
| program > geliş tarihi ve saati yeniden başlatmadan sonra show ile görünür: Geliş: Ali 2026-12-30 08:15 | passed |
| program > geç alma ücreti tarihli alışta da yalnız alış saatine göre hesaplanır: 18:20 alış, 10 dakika ücretinde borç 20 | passed |
| program > geçersiz tarihli geliş (2026-13-01) çıkış kodu 2 ile reddedilir ve hiçbir geliş kaydedilmez | passed |
| program > izinli kişinin alışı yeniden başlatmadan sonra show ile görünür: Alış: Ali, Mehmet Kaya tarafından, 2026-12-30 | passed |
| program > izinli olmayan Eve için pickup çıkış kodu 2 ile reddedilir; show Alış: Ali, Eve tarafından yazmaz, Geliş: Ali  | passed |
| program > menu komutu alerjisi olan çocuğu ve eşleşen yemeği gösterir, eşleşmeyen pilav yemeğini göstermez | passed |
| program > pay 1 0 çıkış kodu 2 ile reddedilir; borç 1500 olarak kalır | passed |
| program > pickup tarih vermezse bugünün tarihi kaydedilir: show Alış: Ali, Mehmet tarafından, {today} 17:40 yazar | passed |
| program > show 2026-12-30 çocuk listesini ve yalnız o günün geliş ve alışlarını gösterir; 2026-12-31 kaydı gösterilmez | passed |
| program > show tarihi verilmezse tüm günlerin geliş kayıtlarını tarihleriyle birlikte gösterir | passed |
| program > tanınmayan komut debtt 1 Bilinmeyen komut: debtt yazar, çıkış kodu 2 olur ve yeni çocuk eklenmez | passed |
| program > tarihi olmayan eski geliş kaydı silinmez; show onu tarihsiz diye gösterir ve sonraki açılışta da görünür | passed |
| program > veli, izinli kişi ve alerji yeniden başlatmadan sonra show ile görünür: Ayşe Demir, Mehmet Kaya, süt | passed |
| program > çok kelimeli çocuk adı --data verilmeden eklenir ve program yeniden başlatılınca show ile görünür | passed |
| program > ödeme kuruşa yuvarlanır: 4000 borçtan pay 1 33.335 sonrası 3966.67, ikinci ödemeden sonra 3933.34 yazar | passed |
| veri > tarihi olan geliş kaydı deserialize ile okunurken date alanı aynen kalır | passed |
| veri > tarihi olmayan eski geliş kaydı silinmez: childId ve time korunur, date alanı yoktur | passed |
| veri > veri serialize ve deserialize ile yazılıp okununca aynı veri çıkar | passed |
| çocuk ve veli kaydı > addChild ilk iki çocuğa 1 ve 2 numaralarını verir | passed |
| çocuk ve veli kaydı > addParent veliyi çocuğa ekler; listAll velisini parents listesinde gösterir | passed |
| çocuk ve veli kaydı > bir çocuğa birden çok alerji kaydedilir ve hepsi allergies listesinde tutulur | passed |
| çocuk ve veli kaydı > bir çocuğun iki velisi eklenme sırasıyla parents listesinde yer alır | passed |
| çocuk ve veli kaydı > birden çok çocuk kendi velileriyle ayrı ayrı listelenir | passed |
| çocuk ve veli kaydı > listAll her çocuğun id, adı, velileri, izinli kişileri ve alerjilerini verir | passed |
