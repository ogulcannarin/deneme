# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `tour_api_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts13bc6d02db57).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 75 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestBook > ayni kisi ikinci kez kaydedilemez ErrTourRule dondurur | passed |
| TestBook > bos kisi adi ErrTourRule dondurur | passed |
| TestBook > dolu tur icin ErrTourRule dondurur | passed |
| TestBook > hatali Book kayitlari degistirmez | passed |
| TestBook > kapasitenin son yeri kabul edilir | passed |
| TestBook > olmayan tur icin Book ErrTourNotFound dondurur | passed |
| TestBook > tur yoksa ve kisi adi bossa once ErrTourNotFound dondurur | passed |
| TestCancel > hatali Cancel kayitlari degistirmez | passed |
| TestCancel > ikinci iptal ErrTourRule dondurur | passed |
| TestCancel > iptalden sonra kalan katilimcilarin sirasi korunur | passed |
| TestCancel > kayitli kisi iptal edilir ve yeniden kaydedilebilir | passed |
| TestCancel > kayitli olmayan kisi icin Cancel ErrTourRule dondurur | passed |
| TestCancel > olmayan tur icin Cancel ErrTourNotFound dondurur | passed |
| TestCreate > bos veya yalnizca bosluk olan ad ErrTourRule dondurur | passed |
| TestCreate > hatali Create kimlik sayacini ilerletmez | passed |
| TestCreate > ilk kimlik 1 olur ve her yeni turda 1 artar | passed |
| TestCreate > kapasite 1den kucukse ErrTourRule dondurur | passed |
| TestCreate > kapasite tam 1 kabul edilir | passed |
| TestGroupBook > grup kalan koltuklardan fazlaysa tamami ErrTourRule ile reddedilir ve kayitlar degismez | passed |
| TestGroupBook > grup kaydi tum kisileri verilen sirayla kaydeder ve kalan koltuk sayisini azaltir | passed |
| TestGroupBook > grup tam kalan koltuk sayisi kadarsa kabul edilir | passed |
| TestGroupBook > grupta ayni isim iki kez gecerse tamami ErrTourRule ile reddedilir ve kimse kaydedilmez | passed |
| TestGroupBook > grupta bos veya yalnizca bosluk olan ad varsa tamami ErrTourRule ile reddedilir ve kimse kaydedilmez | passed |
| TestGroupBook > grupta zaten kayitli bir kisi varsa tamami ErrTourRule ile reddedilir ve kimse kaydedilmez | passed |
| TestGroupBook > olmayan tur icin BookGroup ErrTourNotFound dondurur | passed |
| TestGroupCancel > grup iptali adi gecen tum kisileri siler ve digerlerinin sirasini korur | passed |
| TestGroupCancel > grupta kayitli olmayan bir ad varsa hicbir kisi silinmez ve ErrTourRule dondurulur | passed |
| TestGroupCancel > olmayan tur icin CancelGroup ErrTourNotFound dondurur | passed |
| TestHandleBook > ayni kisinin ikinci kaydi 409 dondurur | passed |
| TestHandleBook > dolu tur icin kayit istegi 409 dondurur | passed |
| TestHandleBook > gecerli kisi kaydi 201 ve kalan sayisi dondurur | passed |
| TestHandleBook > mevcut turda kisi eksik veya bossa 409 dondurur | passed |
| TestHandleBook > olmayan tur icin kayit istegi 404 dondurur | passed |
| TestHandleBook > olmayan turda kisi eksikse 404 kazanir | passed |
| TestHandleBook > sayi olmayan tur kimligi kayit istegini 404 yapar | passed |
| TestHandleCancel > DELETE istegi yol sirasiyla tours, tur kimligi, bookings ve kisi adi olarak verilirse kayitli kisi si | passed |
| TestHandleCancel > DELETE istegi yol sirasiyla tours, tur kimligi, bookings ve kisi adi olarak verilirse kayitli olmayan | passed |
| TestHandleCancel > olmayan tur icin iptal istegi 404 dondurur | passed |
| TestHandleCancel > sayi olmayan tur kimligi iptal istegini 404 yapar | passed |
| TestHandleCreate > ardisik POST kimlikleri 1 ve 2 olur | passed |
| TestHandleCreate > bos veya bosluk ad 400 dondurur | passed |
| TestHandleCreate > eksik name veya capacity alani 400 dondurur | passed |
| TestHandleCreate > gecerli POST ile 201 ve sayisal id doner | passed |
| TestHandleCreate > kapasite sifir veya negatifse 400 dondurur | passed |
| TestHandleCreate > kapasite tam 1 ise 201 doner | passed |
| TestHandleCreate > sayi olmayan kapasite 400 dondurur | passed |
| TestHandleGet > GET ile 200 ve tum alanlar doner | passed |
| TestHandleGet > bos turda attendees bos liste olarak doner | passed |
| TestHandleGet > olmayan tur icin GET 404 dondurur | passed |
| TestHandleGet > sayi olmayan tur kimligi icin GET 404 dondurur | passed |
| TestHandleGroup > DELETE group-bookings yoluyla grup iptal istegi 200 ve kalan koltuk sayisini dondurur | passed |
| TestHandleGroup > DELETE group-bookings yoluyla grup iptal istegi kayitli olmayan kisi icerirse 409 dondurur ve kayitlar | passed |
| TestHandleGroup > DELETE group-bookings yoluyla grup iptal istegi people alani eksikse 409 dondurur | passed |
| TestHandleGroup > grup iptal istegi olmayan veya sayi olmayan tur kimliginde 404 dondurur | passed |
| TestHandleGroup > grup kayit istegi 201 ve kalan koltuk sayisini dondurur | passed |
| TestHandleGroup > grup kayit istegi kapasiteyi asarsa 409 dondurur ve kimse eklenmez | passed |
| TestHandleGroup > grup kayit istegi olmayan veya sayi olmayan tur kimliginde 404 dondurur | passed |
| TestHandleGroup > grup kayit istegi people alani eksikse 409 ve hata govdesi dondurur | passed |
| TestHandleGroup > grup kayit istegi people degerini virgulle boler ve isimleri oldugu gibi alir | passed |
| TestHandleGroup > grup kayit istegi tekrar eden isimde 409 dondurur | passed |
| TestHandlePatch > PATCH ad eksikse 400 ve hata govdesi dondurur | passed |
| TestHandlePatch > PATCH bos veya bosluk ad icin 400 dondurur ve ad degismez | passed |
| TestHandlePatch > PATCH gecerli ad ile 200 ve GET govdesini yeni adla dondurur | passed |
| TestHandlePatch > PATCH olmayan tur icin 404 dondurur | passed |
| TestHandlePatch > PATCH olmayan turda ad eksikse 404 kazanir | passed |
| TestHandlePatch > PATCH sayi olmayan tur kimligi icin 404 dondurur | passed |
| TestHandleUnknown > tanimsiz yontem ve yollar 404 dondurur | passed |
| TestInfo > Remaining kapasite eksi katilimci sayisina esittir | passed |
| TestInfo > katilimcilar kayit sirasiyla listelenir | passed |
| TestInfo > olmayan tur icin Info ErrTourNotFound dondurur | passed |
| TestInfo > yeni turda Name Capacity Remaining ve bos katilimci listesi doner | passed |
| TestRename > Rename bos veya yalnizca bosluk ad icin ErrTourRule dondurur ve ad degismez | passed |
| TestRename > Rename mevcut turun adini degistirir ve Info yeni adi doner | passed |
| TestRename > Rename olmayan tur icin ErrTourNotFound dondurur | passed |
| TestRename > Rename tur yoksa ve ad bossa once ErrTourNotFound dondurur | passed |
