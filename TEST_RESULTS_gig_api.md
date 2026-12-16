# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `gig_api.test.ts`, the acceptance suite the task owner approved before any code was written (ts2357266fdecc).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 43 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| gig api > DELETE /gigs/<id>/bookings/<person> kayıtlı kişiyi 200 ve kalan yerle siler | passed |
| gig api > DELETE kişi kayıtlı değilse 409 döndürür | passed |
| gig api > DELETE konser yoksa 404 döndürür | passed |
| gig api > DELETE segmentindeki yüzde kodlu ad çözülüp kayıtlı adla eşleştirilir | passed |
| gig api > GET /gigs/<id> info sonucunu 200 ile döndürür | passed |
| gig api > GET /gigs/<id> konser yoksa 404 döndürür | passed |
| gig api > Her hata yanıtının gövdesi yalnızca error metninden oluşur | passed |
| gig api > Konser yok ve person eksikken POST bookings 404 döndürür | passed |
| gig api > POST /gigs capacity 0 ise 400 döndürür | passed |
| gig api > POST /gigs capacity 1.5 ise 400 döndürür | passed |
| gig api > POST /gigs capacity alanı eksikse 400 döndürür | passed |
| gig api > POST /gigs geçerli veriyle 201 ve { id } döndürür | passed |
| gig api > POST /gigs ikinci konser için id 2 döndürür | passed |
| gig api > POST /gigs name alanı eksikse 400 döndürür | passed |
| gig api > POST /gigs yalnız boşluklardan oluşan name ile 400 döndürür | passed |
| gig api > POST /gigs/<id>/bookings dolu konserde 409 döndürür | passed |
| gig api > POST /gigs/<id>/bookings geçerli kişiyle 201 ve kalan yer sayısını döndürür | passed |
| gig api > POST /gigs/<id>/bookings konser yoksa 404 döndürür | passed |
| gig api > POST /gigs/<id>/bookings person eksikse 409 döndürür | passed |
| gig api > POST /gigs/<id>/bookings zaten kayıtlı kişide 409 döndürür | passed |
| gig api > Tanımsız yol, tanımsız yöntem ve sayı olmayan id 404 döndürür | passed |
| gig service > Dolu konsere yapılan book hatası kayıtları değiştirmez | passed |
| gig service > Kayıt sırasında hata veren book, katılımcı listesini değiştirmez | passed |
| gig service > Kayıtlı olmayan kişi için cancel hatası kayıtları değiştirmez | passed |
| gig service > NotFoundError, Error sınıfından türetilmiş dışa aktarılmış bir sınıftır | passed |
| gig service > book, boş kişi adıyla RangeError fırlatır | passed |
| gig service > book, kapasite kadar kişi kabul eder ve kalan yer 0 olur | passed |
| gig service > book, kişi zaten kayıtlıysa RangeError fırlatır | passed |
| gig service > book, konser doluyken RangeError fırlatır | passed |
| gig service > book, konser varken yer ve kayıt uygunsa kişiyi katılımcılara ekler | passed |
| gig service > book, konser yoksa NotFoundError fırlatır | passed |
| gig service > cancel, kişi kayıtlı değilse RangeError fırlatır | passed |
| gig service > cancel, kişiyi katılımcılardan çıkarır ve sonra aynı kişi yeniden kaydedilebilir | passed |
| gig service > cancel, konser yoksa NotFoundError fırlatır | passed |
| gig service > createGig, 1den başlayıp her yeni konserde 1 artan kimlik döndürür | passed |
| gig service > createGig, boş isimle RangeError fırlatır | passed |
| gig service > createGig, kapasite -1 ile RangeError fırlatır | passed |
| gig service > createGig, kapasite 0 ile RangeError fırlatır | passed |
| gig service > createGig, kapasite 1.5 ile RangeError fırlatır | passed |
| gig service > createGig, kapasite tam olarak 1 ise konser oluşturur | passed |
| gig service > createGig, yalnız boşluklardan oluşan isimle RangeError fırlatır | passed |
| gig service > info, ad, kapasite, kalan yer ve katılımcıları kayıt sırasıyla döndürür | passed |
| gig service > info, konser yoksa NotFoundError fırlatır | passed |
