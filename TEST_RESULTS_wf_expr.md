# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `wf_expr.test.ts`, the acceptance suite the task owner approved before any code was written (tse523de20ee5b).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 55 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| wf_expr > && ve || ile ! yalnız boolean alır: 1 && true ve !1 ExprError position -1 verir | passed |
| wf_expr > && önceliği || den yüksektir: false || true && false değeri false, true || false && false değeri true | passed |
| wf_expr > + yalnız iki sayıyı ya da iki metni birleştirir: a + 1 ExprError position -1 verir | passed |
| wf_expr > - ve / soldan sağa işlenir: 10 - 4 - 3 değeri 3, 12 / 4 / 3 değeri 1 | passed |
| wf_expr > < karşılaştırması iki sayı ya da iki metin ister: 1 < a ExprError position -1 verir | passed |
| wf_expr > == ve != tür dönüştürmez: 1 == true false, metin 1 ile sayı 1 eşit değil, null == null true | passed |
| wf_expr > beklenmeyen karakterin position değeri 0 tabanlı yeridir: 1 # 2 için 2 | passed |
| wf_expr > beklenmeyen sözcüğün position değeri başladığı yerdir: 1 2 için 2 | passed |
| wf_expr > bulunmayan ad null verir | passed |
| wf_expr > değeri nesne olan ad null verir | passed |
| wf_expr > iki metin + ile birleştirilir: ab + cd değeri abcd | passed |
| wf_expr > iç içe alan okunur: steps.build.output değeri ok | passed |
| wf_expr > kapanmayan tırnakta position açılış tırnağının yeridir: abc için 0, 1 + ab için 4 | passed |
| wf_expr > karşılaştırma toplamadan sonra gelir: 1 + 1 == 2 ve 2 < 10 değeri true, metinler sözlük sırasıyla karşılaştırı | passed |
| wf_expr > karşılaştırmalar zincirlenemez: 1 < 2 < 3 ExprError verir, position 6 | passed |
| wf_expr > metin erken biterse position metnin uzunluğudur: true || 1 + için 11 | passed |
| wf_expr > metin kaçışları: tek tırnak ve ters eğik çizgi çözülür | passed |
| wf_expr > names kısa devre edilen kısımdaki adı da döndürür: false && a.b için a.b | passed |
| wf_expr > names tekrarsız ve artan sıralı ad listesi döndürür: input.ok ve steps.build.output | passed |
| wf_expr > nesne alanları okunur: input.amount > 10 değeri 12 için true | passed |
| wf_expr > ondalıklı sayı: 1.5 * 2 değeri 3 | passed |
| wf_expr > parantez önceliği değiştirir: (1 + 2) * 3 değeri 9 | passed |
| wf_expr > sonucu belirlemeyen sağ taraf değerlendirilir: true && 1 + true ExprError position -1 verir | passed |
| wf_expr > sonucu belirleyen && ve || sağ tarafı değerlendirmez: false && (1 / 0 == 1) false, true || 1 + true true | passed |
| wf_expr > sözdizimi hatası kısa devreyle gizlenmez: false && (1 +) ExprError position 13 verir | passed |
| wf_expr > sıfıra bölme ExprError position -1 verir: 1 / 0 ve 1 / (2 - 2) | passed |
| wf_expr > tekli - ve !: -3 + 5 değeri 2, 2 * -3 değeri -6, !false değeri true | passed |
| wf_expr > yalnız nesnenin kendi alanları okunur: toString null verir | passed |
| wf_expr > çarpma toplamadan önce gelir: 1 + 2 * 3 değeri 7 | passed |
| wf_expr > çıkarma ve tekli eksi yalnız sayı alır: a - b ve -true ExprError position -1 verir | passed |
| wf_history > append seq değerini 1 den başlayıp birer artırarak verir ve saklanan olayı döndürür | passed |
| wf_history > events döndürdüğü kopyayı değiştirmek geçmişi değiştirmez | passed |
| wf_history > events runId verilirse yalnız o koşunun olaylarını seq sırasıyla, verilmezse hepsini döndürür | passed |
| wf_history > replay adım durumunu ve attempts değerini (step_started sayısı) hesaplar | passed |
| wf_history > replay hiç olayı olmayan adımı sonuçta yer almaz | passed |
| wf_history > replay koşunun son durumunu olaylardan kurar: run_done done, run_failed failed, run_cancelled cancelled | passed |
| wf_history > replay olayların dizi sırasından bağımsızdır, seq belirler | passed |
| wf_queue > aynı runId ve stepId ile push eskisinin yerine geçer ve size 1 kalır | passed |
| wf_queue > nextAt en küçük readyAt değerini döndürür; boş kuyrukta null | passed |
| wf_queue > pop döndürdüğü öğeyi kuyruktan çıkarır; hazır öğe yoksa null döner | passed |
| wf_queue > pop hazır öğeler arasında en yüksek öncelikli öğeyi döndürür | passed |
| wf_queue > pop readyAt değeri now den büyük öğeleri atlar, readyAt now a eşit olanı alır | passed |
| wf_queue > remove bir koşunun bütün öğelerini çıkarır ve sayısını döndürür; bilinmeyen koşu için 0 | passed |
| wf_queue > size kuyruktaki öğe sayısını döndürür | passed |
| wf_queue > yerine geçen öğe en son girmiş sayılır | passed |
| wf_queue > öncelik eşitliğinde en küçük readyAt olan öğe seçilir | passed |
| wf_queue > öncelik ve readyAt eşitse önce giren öğe seçilir | passed |
| wf_retry > delayMs attempt 0, -1 ve 1.5 için RangeError fırlatır | passed |
| wf_retry > delayMs attempt 1 için baseMs, attempt 3 için baseMs * factor^2 döndürür (100 ve 400) | passed |
| wf_retry > delayMs attempt maxAttempts ten küçükken sayı, attempt maxAttempts olduğunda null döndürür | passed |
| wf_retry > delayMs aşağı yuvarlar: baseMs 10, factor 1.5 için attempt 2 da 15, attempt 3 te 22 | passed |
| wf_retry > delayMs baseMs 0 iken attempt 1 için 0 döndürür, null değil | passed |
| wf_retry > delayMs maxAttempts 1 iken ilk başarısızlıktan sonra null döndürür | passed |
| wf_retry > delayMs maxMs 0 iken sınır yoktur: attempt 5 için 1600 | passed |
| wf_retry > delayMs maxMs ile sınırlar: maxMs 300 iken attempt 2 için 200, attempt 3 için 300 | passed |
