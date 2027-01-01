# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `alias_api.test.ts`, the acceptance suite the task owner approved before any code was written (tsc97628a91c60).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 63 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| HTTP arayüzü > DELETE /links/<code> 200 ve { deleted: <kod> } döner ve bağlantıyı siler | passed |
| HTTP arayüzü > DELETE /links/<code> bilinmeyen kodda 404 döner | passed |
| HTTP arayüzü > GET /health gibi bilinmeyen yollar 404 döner | passed |
| HTTP arayüzü > GET /links/ (kod yok) 404 döner | passed |
| HTTP arayüzü > GET /links/<code> 302 ve { location } döner ve tıklamayı sayar | passed |
| HTTP arayüzü > GET /links/<code> bilinmeyen kodda 404 döner ve error metni içerir | passed |
| HTTP arayüzü > GET /links/<code>/ sondaki eğik çizgiyle 404 döner ve tıklamayı saymaz | passed |
| HTTP arayüzü > GET /links/<code>/stats 200 ve { code, url, hits } döner; hits başlangıçta 0 olur | passed |
| HTTP arayüzü > GET /links/<code>/stats bilinmeyen kodda 404 döner | passed |
| HTTP arayüzü > GET /links/<code>/stats tıklanma sayısını artırmaz | passed |
| HTTP arayüzü > GET /links/a/b gibi fazla segmentli yol 404 döner | passed |
| HTTP arayüzü > POST /links code boş metin ise 400 döner | passed |
| HTTP arayüzü > POST /links code metin değilse 400 döner | passed |
| HTTP arayüzü > POST /links geçersiz adresle (ftp) 400 döner | passed |
| HTTP arayüzü > POST /links geçersiz kodla (2 karakter) 400 döner | passed |
| HTTP arayüzü > POST /links gövde yoksa 400 döner | passed |
| HTTP arayüzü > POST /links kullanımdaki kodla 400 döner | passed |
| HTTP arayüzü > POST /links url eksikse 400 döner ve gövde yalnız string error alanı içerir | passed |
| HTTP arayüzü > POST /links url metin değilse 400 döner | passed |
| HTTP arayüzü > POST /links verilen kodla 201 ve { code } döner; kod servis üzerinden çözülebilir | passed |
| HTTP arayüzü > POST /links yalnız url ile 201 ve gövde { code: lnk1 } döner | passed |
| HTTP arayüzü > POST /links/<code> 404 döner | passed |
| HTTP arayüzü > PUT /links/<code> gibi diğer yöntemler 404 döner ve bağlantıyı değiştirmez | passed |
| HTTP arayüzü > her hata yanıtının gövdesi yalnız string error alanı içerir | passed |
| servis > bilinmeyen kodu remove etmek NotFoundError fırlatır | passed |
| servis > bilinmeyen kodu resolve etmek NotFoundError fırlatır | passed |
| servis > bilinmeyen kodun hits değeri NotFoundError fırlatır | passed |
| servis > boş metin kodu verilirse (uzunluk 0) RangeError fırlatır ve kod üretilmez | passed |
| servis > büyük harf içeren kod RangeError fırlatır | passed |
| servis > harf ve rakam dışında karakter (tire) içeren kod RangeError fırlatır | passed |
| servis > hits tıklanma sayısını değiştirmez | passed |
| servis > http:// ile başlayan adres ve kod verilmezse ilk kod lnk1 döner | passed |
| servis > http:// veya https:// ile başlamayan adres RangeError fırlatır | passed |
| servis > https:// adresi ve verilen geçerli kod verilirse o kod aynen döner | passed |
| servis > kod 12 karakterse kabul edilir | passed |
| servis > kod 13 karakterse RangeError fırlatır | passed |
| servis > kod 2 karakterse RangeError fırlatır | passed |
| servis > kod 3 karakterse kabul edilir | passed |
| servis > kod verilmezse kullanılmayan ilk lnkN üretilir | passed |
| servis > kod verilmezse lnk1, lnk2, lnk3 sırasıyla üretilir | passed |
| servis > kullanımdaki kod verilirse RangeError fırlatır | passed |
| servis > remove kodu siler; sonrasında resolve NotFoundError fırlatır | passed |
| servis > resolve adresi döndürür ve tıklanma sayısını 1 artırır | passed |
| servis > yalnız rakamlardan oluşan 3 karakterlik kod kabul edilir | passed |
| servis > yeni kodun tıklanma sayısı 0 döner | passed |
| yönlendirme > GET /links/<kod>/history 200 ve { code, history } döner; liste servis history sırasıyla aynıdır | passed |
| yönlendirme > GET /links/<kod>/history bilinmeyen kodda 404 döner ve gövde yalnız string error alanı içerir | passed |
| yönlendirme > GET /links/<kod>/stats yönlendirmeden sonra yine yalnız { code, url, hits } döner | passed |
| yönlendirme > POST /links/<kod>/target 200 ve { code, url } döner ve adresi değiştirir | passed |
| yönlendirme > POST /links/<kod>/target bilinmeyen kodda 404 döner ve gövde yalnız string error alanı içerir | passed |
| yönlendirme > POST /links/<kod>/target geçersiz adresle 400 döner ve adres değişmez | passed |
| yönlendirme > POST /links/<kod>/target url eksikse veya metin değilse 400 döner ve gövde yalnız string error alanı içeri | passed |
| yönlendirme > her adresin açılış sayısı ayrıdır; eski adreslerin sayıları ile güncel adresin açılışları toplam hits değe | passed |
| yönlendirme > history bilinmeyen kodda NotFoundError fırlatır | passed |
| yönlendirme > history güncel adresi içermez; güncel adresteki açılışlar listeye girmez | passed |
| yönlendirme > history her eski adresi, en eskisi önce olacak şekilde, o adresteyken yapılan açılış sayısıyla listeler | passed |
| yönlendirme > history yönlendirilmemiş bir kod için boş dizi döner | passed |
| yönlendirme > retarget bilinmeyen kodda NotFoundError fırlatır ve mevcut bir kodun adresini değiştirmez | passed |
| yönlendirme > retarget bir kodun adresini değiştirir; sonrasında resolve yeni adresi döndürür | passed |
| yönlendirme > retarget http:// veya https:// ile başlamayan adresle RangeError fırlatır ve adresi değiştirmez | passed |
| yönlendirme > retarget https:// ile başlayan adresi de http:// ile başlayan adresi de kabul eder | passed |
| yönlendirme > retarget sonrası kodun toplam tıklanma sayısı eski değerinden devam eder | passed |
| yönlendirme > yönlendirme sonrası yeni adresin açılış sayacı 0 ile başlar | passed |
