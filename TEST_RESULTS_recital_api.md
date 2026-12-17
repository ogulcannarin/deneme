# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `recital_api.test.ts`, the acceptance suite the task owner approved before any code was written (ts807e6c657115).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| GigService > Hata fırlatan book ve cancel çağrıları kayıtlı veriyi değiştirmez | passed |
| GigService > book başarılı olunca kişi katılımcılara eklenir ve boş yer bir azalır | passed |
| GigService > book boş veya yalnız boşluk olan kişi için RangeError fırlatır | passed |
| GigService > book kapasite dolduğunda RangeError fırlatır; kapasite tam dolana kadar kabul eder | passed |
| GigService > book kişi zaten kayıtlıysa RangeError fırlatır | passed |
| GigService > book olmayan konser için NotFoundError fırlatır | passed |
| GigService > book olmayan konserde kişi boşken NotFoundError fırlatır | passed |
| GigService > cancel başarılı olunca kişi katılımcılardan çıkar ve boş yer bir artar | passed |
| GigService > cancel kayıtlı olmayan kişi için RangeError fırlatır | passed |
| GigService > cancel olmayan konser için NotFoundError fırlatır | passed |
| GigService > createGig boş veya yalnız boşluklardan oluşan ad için RangeError fırlatır | passed |
| GigService > createGig ilk kimliği 1 döndürür ve her yeni konserde 1 artar | passed |
| GigService > createGig kapasite 0 veya -1 için RangeError fırlatır; kapasite 1 kabul edilir | passed |
| GigService > createGig tam sayı olmayan kapasite (1.5) için RangeError fırlatır | passed |
| GigService > info name, capacity, remaining ve attendees alanlarını döndürür; katılımcılar kayıt sırasındadır | passed |
| GigService > info olmayan konser için NotFoundError fırlatır | passed |
| handle > DELETE /gigs/<id>/bookings/<person> başarılı olunca 200 ve { remaining } döndürür | passed |
| handle > DELETE kayıtlı olmayan kişi için 409 döndürür | passed |
| handle > DELETE olmayan konser için 404 döndürür | passed |
| handle > DELETE yol parçasındaki kişi adı yüzde-kodlamayla çözülür ve eşleştirilir | passed |
| handle > GET /gigs/<id> konser bilgisini 200 ile döndürür | passed |
| handle > GET /gigs/<id> olmayan konser için 404 döndürür | passed |
| handle > POST /gigs boşluk adıyla 400 döndürür | passed |
| handle > POST /gigs eksik veya geçersiz alanla 400 ve { error } döndürür | passed |
| handle > POST /gigs geçerli gövdeyle 201 ve { id } döndürür | passed |
| handle > POST /gigs kapasite 0 ile 400 döndürür | passed |
| handle > POST /gigs/<id>/bookings başarılı olunca 201 ve { remaining } döndürür | passed |
| handle > POST /gigs/<id>/bookings boşluktan oluşan person için 409 döndürür | passed |
| handle > POST /gigs/<id>/bookings kural hatasında 409 döndürür | passed |
| handle > POST /gigs/<id>/bookings olmayan konser için 404 döndürür | passed |
| handle > POST /gigs/<id>/bookings person eksikse 409 döndürür | passed |
| handle > Sayı olmayan <id> 404 döndürür | passed |
| handle > Tanımsız yöntem veya yol 404 döndürür | passed |
| handle > info sonucu ile GET /gigs/<id> gövdesi aynıdır | passed |
