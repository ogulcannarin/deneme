# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `price_watch.test.ts`, the acceptance suite the task owner approved before any code was written (tsc38219cabfab).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| aynı anda çalışan iki process tek istek için tek uyarı gönderir | passed |
| aynı fiyat mesajından doğan uyarılar müşteri adı sırasıyla yayınlanır | passed |
| aynı müşteri ve ürün için yeni watch eskisinin yerine geçer | passed |
| bir mağazanın fiyat mesajı başka mağazanın isteklerini uyarmaz ve fiyatını değiştirmez | passed |
| bir mağazanın istekleri başka mağazada görünmez | passed |
| close bağlantıları kapatır ve değer döndürmeden tamamlanır | passed |
| fiyat hedefe eşit ya da hedefin altındaysa istek uyarılır ve uyarı {customer, product, price} içerir | passed |
| fiyat hedefin üstündeyse istek uyarılmaz ve bekleyen istek kalır | passed |
| hiç fiyat işlenmemişse lastPrice null döner ve watch fiyat kaydetmez | passed |
| init alerts.<shop> exchange değerini kalıcı fanout olarak tanımlar | passed |
| init prices.<shop> kuyruğunu argümansız ve kalıcı (durable) olarak tanımlar | passed |
| init tekrar çağrılınca hata vermez ve istekler saklanmaya devam eder | passed |
| istekler PostgreSQL veritabanında saklanır ve başka bir PriceWatch örneği aynı istekleri görür | passed |
| işlenen fiyat mesajı process sonrası kuyrukta kalmaz | passed |
| kimse izlemese de geçerli fiyat mesajı lastPrice değerini günceller | passed |
| kurala uymayan mesajlar atılır: process hata fırlatmaz, mesaj kuyruktan çıkar ve etkisi olmaz | passed |
| kuyruk boşken process beklemeden 0 döner | passed |
| mesajdaki fazla alanlar yok sayılır ve geçerli mesaj işlenir | passed |
| price 0 ve seq 1 geçerlidir; hedefi 1 olan istek price 0 ile uyarılır | passed |
| process bu çağrıda yayınlanan uyarı sayısını döner | passed |
| seq sırası bozuksa önce gelen büyük seq işlenir, sonra gelen küçük seq etkisiz kalır | passed |
| seq önceki en büyük seq ile aynıysa mesaj etkisizdir | passed |
| seq, o üründe işlenmiş en büyük seq değerinden küçükse mesaj etkisizdir | passed |
| unwatch olmayan bir istek için false döner | passed |
| unwatch var olan isteği kaldırır ve true döner, sonra aynı istek için false döner | passed |
| uyarılan istek silinir ve sonraki fiyat mesajlarında tekrar uyarılmaz | passed |
| watch hedef 0, negatif, kesirli, NaN ya da Infinity ise RangeError fırlatır ve hiçbir şey kaydetmez | passed |
| watch hedef 1 tam sayısını kabul eder | passed |
| watch hedef fiyatı kaydeder ve watchers bunu {customer, target} olarak döner | passed |
| watch uyarı göndermez; istek bir sonraki fiyat mesajını bekler | passed |
| watchers müşteri adlarını düz string karşılaştırmasıyla sıralar (büyük harf önce gelir) | passed |
| watchers yalnızca istenen ürünün isteklerini döner | passed |
