# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_cart.test.ts`, the acceptance suite the task owner approved before any code was written (ts269fda3f1ba8).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 26 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| SABIT50 kodu > SABIT50 boş sepette 0 döner | passed |
| SABIT50 kodu > SABIT50 toplam 50 dan küçükken sonuç 0 ın altına inmez ve 0 döner | passed |
| SABIT50 kodu > SABIT50 toplam 51 iken sonuç 1 döner | passed |
| SABIT50 kodu > SABIT50 toplam tam 50 iken sonuç 0 döner | passed |
| SABIT50 kodu > SABIT50 toplamdan 50 düşer: 120 için 70 döner | passed |
| YUZDE10 kodu > YUZDE10 boş sepette 0 döner | passed |
| YUZDE10 kodu > YUZDE10 tam onda bir olan toplamda 1000 için 900 döner | passed |
| YUZDE10 kodu > YUZDE10 toplam 19 iken 18 döner | passed |
| YUZDE10 kodu > YUZDE10 toplam 9 iken indirim uygulamaz ve 9 döner | passed |
| YUZDE10 kodu > YUZDE10 toplamın onda birinin aşağı yuvarlanmışını düşer: 995 için 896 | passed |
| bilinmeyen kod > UnknownCodeError sınıfından oluşturulan bir nesne Error örneğidir | passed |
| bilinmeyen kod > bilinmeyen kod FOO için UnknownCodeError fırlatılır | passed |
| bilinmeyen kod > boş string kodu UnknownCodeError fırlatır | passed |
| bilinmeyen kod > geçerli SABIT50 kodu UnknownCodeError fırlatmaz ve 100 toplamdan 50 düşer, sonuç 50 olur | passed |
| bilinmeyen kod > küçük harfli yuzde10 kodu UnknownCodeError fırlatır | passed |
| dışa aktarım > cartTotal ve UnknownCodeError r8_cart modülünden dışa aktarılır ve boş sepet 0 döner | passed |
| indirim yok > kod undefined verilirse toplam aynen döner | passed |
| indirim yok > kod verilmezse toplam aynen döner | passed |
| sepet toplamı > boş sepetin toplamı 0 dır | passed |
| sepet toplamı > geçerli kalemlerin yanında bir kalemin qty si 0 ise RangeError fırlatılır | passed |
| sepet toplamı > qty -1 ise RangeError fırlatılır | passed |
| sepet toplamı > qty 0 ise RangeError fırlatılır | passed |
| sepet toplamı > qty 1 kabul edilir ve toplam price * 1 olur | passed |
| sepet toplamı > qty 1.5 ise RangeError fırlatılır | passed |
| sepet toplamı > qty geçersizse bilinmeyen kod olsa bile önce RangeError fırlatılır | passed |
| sepet toplamı > toplam her kalemin price * qty değerlerinin toplamıdır | passed |
