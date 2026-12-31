# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `allergies_menu.test.ts`, the acceptance suite the task owner approved before any code was written (ts2655857f886f).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 39 passed, 0 failed.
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
| faturalama > farklı bir ay faturalanınca aylık ücret tekrar eklenir | passed |
| faturalama > geç alma ücreti, kapanıştan sonraki dakika sayısı çarpı dakika ücretidir ve borca eklenir | passed |
| faturalama > iki velinin borcu tektir: bir velinin ödemesi diğer velinin gördüğü borcu da azaltır | passed |
| faturalama > kapanış saatinde (18:00) alınan çocuk için geç alma ücreti 0 olur | passed |
| faturalama > kapanış saatinden bir dakika sonra (18:01) alınan çocuk için 1 dakika ücreti alınır | passed |
| faturalama > kapanış saatinden önce (17:30) alınan çocuk için geç alma ücreti 0 olur | passed |
| faturalama > kredi bir sonraki aylık ücretten düşülür: -500 kredi, 2026-04 faturası sonrası debt 1000 | passed |
| faturalama > kredi bir sonraki geç alma ücretinden düşülür: -500 kredi, 200 geç alma ücreti sonrası debt -300 | passed |
| faturalama > kısmi ödeme borcu ödenen tutar kadar azaltır (1500 borç, 500 ödeme, debt 1000) | passed |
| faturalama > ödeme borca tam eşitse borç 0 olur | passed |
| faturalama > ödeme borçtan büyükse fark kredi olarak kalır ve borç negatif görünür (1500 borç, 2000 ödeme, debt -500) | passed |
| giriş ve alış > arrive, arrivals listesine childId ve time (HH:MM, örn. 08:15) olarak kayıt ekler | passed |
| giriş ve alış > izinli kişi pickUp ile alırsa pickups listesine childId, collector ve time (örn. 17:40) eklenir | passed |
| giriş ve alış > izinli olmayan birine pickUp Error fırlatır ve pickups listesine hiçbir kayıt eklenmez | passed |
| program > --data kayit.json verilince kayıtlar bu dosyaya yazılır ve dosyada Ali bulunur | passed |
| program > 10 TL dakika ücreti, 18:00 kapanış ve 18:20 alış için debt of parent 1: 200 yazar | passed |
| program > aylık ücret faturalanınca debt komutu debt of parent 1: 1500 yazar | passed |
| program > fazla ödeme debt of parent 1: -500 olarak görünür, sonraki faturadan düşülür ve debt of parent 1: 1000 olur | passed |
| program > geliş saati yeniden başlatmadan sonra show ile görünür: Ali 08:15 | passed |
| program > izinli kişinin alışı yeniden başlatmadan sonra show ile görünür: Ali by Mehmet Kaya 17:40 | passed |
| program > izinli olmayan Eve için pickup çıkış kodu 2 ile reddedilir; show Ali by Eve 17:40 göstermez, Ali 08:15 gösteri | passed |
| program > menu komutu alerjisi olan çocuğu ve eşleşen yemeği gösterir, eşleşmeyen pilav yemeğini göstermez | passed |
| program > veli, izinli kişi ve alerji yeniden başlatmadan sonra show ile görünür: Ayşe Demir, Mehmet Kaya, süt | passed |
| program > çok kelimeli çocuk adı --data verilmeden eklenir ve program yeniden başlatılınca show ile görünür | passed |
| veri > veri serialize ve deserialize ile yazılıp okununca aynı veri çıkar | passed |
| çocuk ve veli kaydı > addChild ilk iki çocuğa 1 ve 2 numaralarını verir | passed |
| çocuk ve veli kaydı > addParent veliyi çocuğa ekler; listAll velisini parents listesinde gösterir | passed |
| çocuk ve veli kaydı > bir çocuğa birden çok alerji kaydedilir ve hepsi allergies listesinde tutulur | passed |
| çocuk ve veli kaydı > bir çocuğun iki velisi eklenme sırasıyla parents listesinde yer alır | passed |
| çocuk ve veli kaydı > birden çok çocuk kendi velileriyle ayrı ayrı listelenir | passed |
| çocuk ve veli kaydı > listAll her çocuğun id, adı, velileri, izinli kişileri ve alerjilerini verir | passed |
