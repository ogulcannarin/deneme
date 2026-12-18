# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `flag_rules.test.ts`, the acceptance suite the task owner approved before any code was written (tsc642d18bab85).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 50 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| FlagError ve define dogrulamasi > FlagError Error sinifindan tureyerek mesajini tutar | passed |
| FlagError ve define dogrulamasi > bos variants ile define FlagError firlatir | passed |
| FlagError ve define dogrulamasi > defaultVariant variants icinde degilse define FlagError firlatir | passed |
| FlagError ve define dogrulamasi > gecersiz op ile define FlagError firlatir | passed |
| FlagError ve define dogrulamasi > in kosulunda value dizi degilse define FlagError firlatir | passed |
| FlagError ve define dogrulamasi > kuralin variant degeri variants icinde degilse define FlagError firlatir | passed |
| FlagError ve define dogrulamasi > rollout -1 ile define FlagError firlatir | passed |
| FlagError ve define dogrulamasi > rollout 0 ve 100 kabul edilir ve define hata firlatmaz | passed |
| FlagError ve define dogrulamasi > rollout 1.5 ile define FlagError firlatir | passed |
| FlagError ve define dogrulamasi > rollout 101 ile define FlagError firlatir | passed |
| FlagError ve define dogrulamasi > tekrarli variants ile define FlagError firlatir | passed |
| FlagStore degerlendirme > evaluate attrs verilmezse bos nesne kabul edilir: bos kosullu kural uygulanir | passed |
| FlagStore degerlendirme > evaluate kuralin rollout degerini kullanir: new-checkout icin u1 rollout 76 ile uygulanmaz, 77 | passed |
| FlagStore degerlendirme > evaluateAll attrs verilmezse bos nesneyle degerlendirir | passed |
| FlagStore degerlendirme > evaluateAll her tanimli bayragin degerlendirilmis varyantini dondurur | passed |
| FlagStore degerlendirme > evaluateAll kapali bayrak icin varsayilan varyanti dondurur | passed |
| FlagStore degerlendirme > gecersiz kilma varsa neden override ile o varyant doner, kural eslese bile | passed |
| FlagStore degerlendirme > hicbir kural uygulanmazsa varsayilan varyant neden default ile doner | passed |
| FlagStore degerlendirme > ilk kural uygulanmazsa sonraki uygulanabilir kuralin indeksi doner | passed |
| FlagStore degerlendirme > ilk uygulanabilir kuralin varyanti ve 0 tabanli ruleIndex doner | passed |
| FlagStore degerlendirme > olmayan varyant icin setOverride FlagError firlatir | passed |
| FlagStore degerlendirme > setEnabled(false) bayragi kapatir: varsayilan ve neden off, kural eslese bile | passed |
| FlagStore degerlendirme > setEnabled(true) kapatilmis bayragi yeniden acar | passed |
| FlagStore degerlendirme > setOverride null ile kullanicinin gecersiz kilmasi kaldirilir | passed |
| FlagStore degerlendirme > tanimsiz anahtarda setEnabled, setOverride ve evaluate FlagError firlatir | passed |
| FlagStore degerlendirme > yeni tanimlanan bayrak acik baslar: kuralsiz degerlendirme default nedeniyle doner | passed |
| FlagStore degerlendirme > yeniden tanimlama acik/kapali durumunu korur: kapaliyken kapali kalir | passed |
| FlagStore degerlendirme > yeniden tanimlama kullanici gecersiz kilmalarini siler | passed |
| FlagStore degerlendirme > yeniden tanimlama tanimi degistirir: yeni varsayilan doner | passed |
| bucket > bucket metni UTF-16 kod birimleri uzerinde FNV-1a ile hesaplar (yerel hesapla karsilastirma, kod birimi bazli e | passed |
| bucket > bucket sonucu her girdi icin 0 ile 99 arasinda tam sayidir | passed |
| bucket > bucket(new-checkout, u1) 76 dondurur | passed |
| matches > bilinmeyen op icin matches false dondurur | passed |
| matches > contains: oznitelik degeri kosul metnini iceriyorsa true, ters yonde false | passed |
| matches > contains: oznitelik sayiysa veya kosul degeri metin degilse false | passed |
| matches > eq: oznitelik degeri kosul degerine esitse true, esit degilse false | passed |
| matches > eq: sayi 3 ile metin 3 esit sayilmaz | passed |
| matches > gt ve lt: metin oznitelik veya metin kosul degeriyle false dondurur | passed |
| matches > gt: oznitelik kosul degerinden buyukse true, esitse false | passed |
| matches > in: karsilastirma kati esitlikle yapilir (1 ile metin 1 eslesmez) | passed |
| matches > in: oznitelik degeri dizideyse true, degilse false | passed |
| matches > lt: oznitelik kosul degerinden kucukse true, esitse false | passed |
| matches > neq: degerler farkliysa true, ayniysa false | passed |
| matches > oznitelik yoksa eq, in, gt ve contains icin matches false dondurur | passed |
| ruleApplies > bos kosul listesi ve rollout yoksa kural uygulanir | passed |
| ruleApplies > kosullardan biri saglanmazsa kural uygulanmaz | passed |
| ruleApplies > rollout 0 hicbir kullanici icin kurali uygulamaz | passed |
| ruleApplies > rollout 100 her kullanici icin kurali uygular | passed |
| ruleApplies > rollout 76 iken u1 (kova 76) icin kural uygulanmaz | passed |
| ruleApplies > rollout 77 iken u1 (kova 76) icin kural uygulanir | passed |
