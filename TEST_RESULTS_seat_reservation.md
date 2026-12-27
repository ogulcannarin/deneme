# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `seat_reservation.test.ts`, the acceptance suite the task owner approved before any code was written (tsb6aa349be7b4).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| aynı koltuk id’si farklı gösterimlerde birbirinden bağımsızdır | passed |
| aynı koltuk iki eşzamanlı createHold çağrısından yalnızca birinde tutulabilir | passed |
| aynı tutum ikinci kez onaylanınca hata vermez, satış değişmez ve koltuklar sold kalır | passed |
| başka alıcının tuttuğu koltuğu içeren createHold Error fırlatır ve aynı istekteki boş koltuklar tutulmaz | passed |
| bir bağlantı havuzunda yapılan tutma, başka bir havuzdan seatStatus ile görülür | passed |
| bir tutum expiresAt anından önce held, expiresAt anında free sayılır | passed |
| boş seatIds ile createHold Error fırlatır | passed |
| createHold birden fazla koltuğu tek çağrıda tutar ve hepsi held olur | passed |
| createHold hata mesajı çakışan koltuk id’sini içerir | passed |
| createHold ile tutulan koltuklar seatStatus ile held olarak görünür | passed |
| createHold tek koltuk için boş olmayan bir holdId ve now + ttlSeconds saniye değerinde expiresAt döndürür | passed |
| releaseExpired satılmış koltukları etkilemez ve saymaz | passed |
| releaseExpired süresi dolmamış tutumu saymaz ve onun koltuklarını held bırakır | passed |
| releaseExpired süresi dolmuş tutum sayısını döndürür ve aynı zamanda ikinci çağrıda 0 döndürür | passed |
| releaseExpired süresi dolmuş tutum yoksa 0 döndürür | passed |
| satılmış bir koltuğu içeren createHold Error fırlatır | passed |
| seatStatus istenen her koltuk için free, held veya sold değerini içeren bir kayıt döndürür | passed |
| süre dolmadan onaylanan ödeme koltukları sold yapar ve ilerleyen zamanda da sold kalır | passed |
| süresi dolmuş bir koltuk, boş bir koltukla birlikte aynı createHold isteğinde tutulabilir | passed |
| süresi dolmuş bir tutumun koltukları seatStatus ile free görünür | passed |
| süresi dolmuş bir tutumun koltukları yeni createHold ile tekrar tutulabilir | passed |
| süresi dolmuş bir tutumun ödemesi Error fırlatır ve koltuklar free kalır | passed |
| ttlSeconds 1 kabul edilir ve expiresAt now + 1 saniyedir | passed |
| ttlSeconds sıfır veya negatifken createHold Error fırlatır ve hiçbir koltuk tutulmaz | passed |
| var olmayan holdId ile confirmPayment Error fırlatır | passed |
