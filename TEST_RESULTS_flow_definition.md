# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `flow_definition.test.ts`, the acceptance suite the task owner approved before any code was written (tsf1a697f562a8).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 134 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Engine > a failing step with a delay becomes ready again and is not claimable before the delay | passed |
| Engine > a second start with the same key returns the first run id and creates no new run | passed |
| Engine > a step waits for its needs and becomes ready after complete | passed |
| Engine > a step whose dependencies are all skipped is skipped without evaluating its when | passed |
| Engine > a step whose when is false is skipped and the run stays running while another step is ready | passed |
| Engine > a when that throws fails the step at once with reason when and fails the run | passed |
| Engine > a when that yields a non-boolean fails the step with reason when | passed |
| Engine > cancel returns false for a run that is already done | passed |
| Engine > cancel returns true for a running run and a second cancel returns false | passed |
| Engine > claim and tick with a now smaller than an earlier now throw RangeError | passed |
| Engine > claim applies tick: a timed out step fails before the claim and claim returns null | passed |
| Engine > claim returns null when no step is ready | passed |
| Engine > claim returns the highest-priority ready step with attempt 1 | passed |
| Engine > complete after a timeout returns false | passed |
| Engine > complete or fail for a step id that does not exist returns false | passed |
| Engine > complete with a wrong attempt number returns false and leaves the step running | passed |
| Engine > complete with the running attempt finishes a single-step run and sets the output | passed |
| Engine > failing a step with no retry fails the run and cancels its unfinished steps | passed |
| Engine > history records run_started, step_ready, step_started, step_done and run_done, and run_done is the last event | passed |
| Engine > input given to start is copied: later changes do not affect when evaluation | passed |
| Engine > output passed to complete is copied and run() returns a copy | passed |
| Engine > run and complete throw RangeError for an unknown run id | passed |
| Engine > run() lists steps in definition order with state, attempts and null output for steps without output | passed |
| Engine > start returns R000001 for the first run and R000002 for the second | passed |
| Engine > start with a now smaller than an earlier now throws RangeError and changes nothing | passed |
| Engine > start with an unknown definition id throws RangeError and stores no key | passed |
| Engine > step_retry event carries the attempt and reason | passed |
| Engine > step_started and step_done carry the attempt and a null reason | passed |
| Engine > tick fails a running step at timeoutMs with reason timeout and returns the count | passed |
| Engine > when delayMs returns null the step fails and the run fails after maxAttempts attempts | passed |
| Engine > when sees input and the output of a done dependency | passed |
| History > append seq degerini 1 ile baslatir ve her eklemede birer artirir | passed |
| History > events() kopya doner; donen diziyi ve elemanlarini degistirmek gecmisi degistirmez | passed |
| History > events() tum olaylari eklenme sirasiyla, events(runId) yalniz o kosunun olaylarini doner | passed |
| History > replay adim denemesini step_started sayisiyla ve son durumu seq sirasina gore hesaplar | passed |
| History > replay hic olayi olmayan adimi sonuca koymaz | passed |
| History > replay olay dizisinin sirasindan bagimsizdir, seq sirasi gecerlidir | passed |
| History > run_cancelled ve step_cancelled olaylarinda kosu ve adim cancelled olur | passed |
| History > step_failed ve run_failed olaylarinda adim ve kosu failed olur | passed |
| History > step_retry olayindan sonra adim ready durumunda kalir ve attempts degismez | passed |
| ReadyQueue > ayni runId ve stepId ile push eskiyi degistirir, size 1 kalir ve yeni priority kullanilir | passed |
| ReadyQueue > bos kuyrukta pop null doner ve size 0, nextAt null | passed |
| ReadyQueue > degistirilen oge en son girmis sayilir ve esit oncelikte sona kalir | passed |
| ReadyQueue > hazir ogeler arasinda en yuksek priority secilir | passed |
| ReadyQueue > nextAt en kucuk readyAt degerini doner | passed |
| ReadyQueue > priority esitse en kucuk readyAt secilir | passed |
| ReadyQueue > priority ve readyAt esitse once giren oge secilir | passed |
| ReadyQueue > readyAt simdiki zamandan buyuk olan oge pop ile donmez | passed |
| ReadyQueue > readyAt tam olarak now degerine esitse oge hazirdir | passed |
| ReadyQueue > remove o kosunun tum ogelerini siler ve silinen sayisini doner | passed |
| ReadyQueue > remove olmayan kosu icin 0 doner | passed |
| criticalPath > chains only follow needs links: an unlinked longer step alone can be the result | passed |
| criticalPath > on equal total duration returns the chain whose step sequence comes first by definition index | passed |
| criticalPath > returns an empty list when no step is done | passed |
| criticalPath > returns the chain of done steps linked by needs with the largest total duration | passed |
| delayMs > attempt 0 icin RangeError firlatir | passed |
| delayMs > attempt maxAttempts degerinden bir kucukse hala bir sure doner | passed |
| delayMs > attempt maxAttempts degerine esit olunca null doner | passed |
| delayMs > attempt negatif icin RangeError firlatir | passed |
| delayMs > attempt tam sayi degilse RangeError firlatir (1.5) | passed |
| delayMs > baseMs 0 ise her deneme icin 0 doner | passed |
| delayMs > baseMs ve factor ile ustel artan bekleme suresi verir (100, 200, 400, 800) | passed |
| delayMs > hesaplanan sure maxMs ile tam esitse maxMs doner (400) | passed |
| delayMs > maxAttempts 1 ise ilk basarisizlik icin null doner | passed |
| delayMs > maxMs 0 ise ust sinir yoktur | passed |
| delayMs > sonuc asagi yuvarlanir (baseMs 7, factor 1.5, attempt 2 icin 10) | passed |
| delayMs > sonuc maxMs ile sinirlanir (500) | passed |
| flow_expr: ifade dili > ad yalnizca nesnenin kendi alanlarini okur (toString null verir) | passed |
| flow_expr: ifade dili > beklenmeyen karakter ya da sozcugun sozdizimi konumu 0 tabanlidir (1 @ 2 ve 1 2 icin 2) | passed |
| flow_expr: ifade dili > bulunmayan ad ve nesnede olmayan yol null verir | passed |
| flow_expr: ifade dili > carpma ve bolme toplamadan once gelir (1 + 2 * 3 = 7, (1 + 2) * 3 = 9) | passed |
| flow_expr: ifade dili > carpma, bolme ve tekli eksi yalniz sayi alir, diger tiplerde ExprError verir (konum -1) | passed |
| flow_expr: ifade dili > degeri nesne olan ad null verir | passed |
| flow_expr: ifade dili > esitlik ve esit degil tur donusturmeden karsilastirir (1 == 1.0 dogru, sayi ile metin esit degil | passed |
| flow_expr: ifade dili > kapanmayan tirnakta sozdizimi konumu acilis tirnaginin yeridir (acik tirnakli 1 + icin 4) | passed |
| flow_expr: ifade dili > karsilastirma sayi ile metni ya da boolean degerleri karsilastirinca ExprError verir (konum -1) | passed |
| flow_expr: ifade dili > karsilastirma zincirlenemez: 1 < 2 < 3 ExprError verir ve konum 6 dir | passed |
| flow_expr: ifade dili > kucuktur ve buyuktur karsilastirmalari iki sayi ya da iki metin alir | passed |
| flow_expr: ifade dili > mantik islemleri yalniz boolean alir, diger tiplerde ExprError verir (konum -1) | passed |
| flow_expr: ifade dili > metin erken biterse sozdizimi konumu metnin uzunlugudur (1 + icin 3) | passed |
| flow_expr: ifade dili > names ad listesini tekrarsiz ve artan sirada verir | passed |
| flow_expr: ifade dili > names sabit ifadede bos liste verir | passed |
| flow_expr: ifade dili > names sozdizimi hatasinda ExprError firlatir (1 + icin konum 3) | passed |
| flow_expr: ifade dili > nokta ile baglanan ad nesnenin alanini okur (steps.build.output) | passed |
| flow_expr: ifade dili > sayi sabitleri 12 ve 1.5 olarak degerlenir | passed |
| flow_expr: ifade dili > sifira bolme ExprError verir (konum -1) | passed |
| flow_expr: ifade dili > sozdizimi hatasi kisa devreyle gizlenmez (true || 1 < 2 < 3 icin 14, false && (1 + icin 13) | passed |
| flow_expr: ifade dili > tek tirnakli metin sabiti icindeki kacis dizilerini cozer | passed |
| flow_expr: ifade dili > tekli ! ve eksi carpmadan once gelir (-2 * 3 = -6, !true || true sonucu true) | passed |
| flow_expr: ifade dili > toplama iki sayiyi toplar ve iki metni birlestirir (1 + 2 = 3, metin + metin) | passed |
| flow_expr: ifade dili > toplama sayi ile metni karistirinca ExprError verir (konum -1) | passed |
| flow_expr: ifade dili > toplama, cikarma, carpma ve bolme soldan saga islenir (1 - 2 - 3 = -4, 8 / 4 / 2 = 1) | passed |
| flow_expr: ifade dili > true, false ve null sabitleri kendi degerlerini verir | passed |
| flow_expr: ifade dili > ve (&&) veya (||) den once gelir (true || false && false sonucu true) | passed |
| flow_expr: ifade dili > ve ve veya sag taraf degerlendirilince tip hatasi verir (true && 1 icin konum -1) | passed |
| flow_expr: ifade dili > ve ve veya sonucu belirleyen sag tarafi degerlendirmez | passed |
| parseDefinition ve order > akis id si bozukken cycle raporlanmaz (bad_id tek sorun olarak doner) | passed |
| parseDefinition ve order > ayni id ikinci kez gelirse duplicate_id ile ikinci adim raporlanir (a) | passed |
| parseDefinition ve order > bagimlilik dongusu cycle ile step null olarak raporlanir | passed |
| parseDefinition ve order > bir adim kendisine ihtiyac duyarsa unknown_need raporlanir ve cycle raporlanmaz | passed |
| parseDefinition ve order > bir adimda ayni kod iki kez olussa da bir kez raporlanir (iki olmayan ihtiyac icin tek unknow | passed |
| parseDefinition ve order > eksik adim alanlari varsayilanlarla dolar: needs [], when null, priority 0, timeoutMs null, r | passed |
| parseDefinition ve order > gecersiz adim id si bad_id ile o adimin id siyle raporlanir (A) | passed |
| parseDefinition ve order > gecersiz akis id si bad_id ile ve step null ile raporlanir (Flow) | passed |
| parseDefinition ve order > gecersiz tanim DefinitionError firlatir ve Error alt sinifidir | passed |
| parseDefinition ve order > id 31 karakter ([a-z][a-z0-9_]{0,30}) kabul edilir, 32 karakter bad_id olur | passed |
| parseDefinition ve order > olmayan bir adim ihtiyaci unknown_need ile ihtiyac duyan adim icin raporlanir (b) | passed |
| parseDefinition ve order > order esit priority de tanim sirasini korur (x, y, z) | passed |
| parseDefinition ve order > order ihtiyaci olan adimi daha yuksek priority olsa da ihtiyaclarindan sonra koyar (a, b) | passed |
| parseDefinition ve order > order once ihtiyaclar gelir, sonra ayni anda secilebilenlerde priority buyuk olan gelir (c, a | passed |
| parseDefinition ve order > parseDefinition girdi nesnesini degistirmez | passed |
| parseDefinition ve order > priority tam sayi degilse bad_value; negatif tam sayi kabul edilir (1.5 icin bad_value, -3 ka | passed |
| parseDefinition ve order > retry nesnesinde eksik alanlar kendi varsayilanlarini alir (maxAttempts 3 ve baseMs 100 icin  | passed |
| parseDefinition ve order > retry.baseMs -1 bad_value verir; retry.factor 0.5 bad_value verir; factor 2.5 kabul edilir | passed |
| parseDefinition ve order > retry.maxAttempts 0 ve 11 bad_value verir; 1 ve 10 kabul edilir | passed |
| parseDefinition ve order > sorunlar adim sirasiyla listelenir (once unknown_need sonra duplicate_id) | passed |
| parseDefinition ve order > sozdizimi hatali when bad_when ile raporlanir (input.n >) | passed |
| parseDefinition ve order > steps bos ise bad_value (step null) doner; 100 adim kabul edilir, 101 adim bad_value verir | passed |
| parseDefinition ve order > timeoutMs 0 bad_value verir; null ve pozitif tam sayi kabul edilir (0 icin bad_value, 1500 ka | passed |
| parseDefinition ve order > when icinde bagimli adimin ciktisi ve input kabul edilir | passed |
| parseDefinition ve order > when icinde bagimli olmayan adimin durumu bad_when verir (steps.a.state, a bagimli degil) | passed |
| parseDefinition ve order > when icinde izin verilmeyen ad (other.x) bad_when verir | passed |
| stepStats > avgMs yarim yukari yuvarlanir (1.5 icin 2) | passed |
| stepStats > hic done olmayan adimda avgMs ve p95Ms null olur | passed |
| stepStats > sonuc stepId ye gore artan siralanir | passed |
| stepStats > step_done sayisi ve failures (step_retry + step_failed) dogru sayilir; avgMs 20, p95Ms 30 doner | passed |
| stepStats > yalniz step_started olan adimlar sonuca girer | passed |
| stepStats > yirmi denemede p95Ms 19 ve avgMs 11 doner | passed |
| summary > bilinmeyen kosu icin summary RangeError firlatir | passed |
| summary > bitmemis kosuda state running, endedAt ve durationMs null olur | passed |
| summary > bitmis kosu icin state done, startedAt, endedAt ve durationMs (350 - 100 = 250) doner | passed |
| summary > retries yalniz o kosunun step_retry olaylarinin sayisidir (2) | passed |
| summary > run_failed olaylı kosunun state degeri failed olur | passed |
| summary > skipped atlanan adimlarin id lerini artan sirada doner | passed |
