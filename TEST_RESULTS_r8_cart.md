# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_cart.test.ts`, the acceptance suite the task owner approved before any code was written (ts6b770cf9f9d1).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| cartTotal > SABIT50 kodu 200 toplamından 50 düşer ve sonuç 150 olur | passed |
| cartTotal > SABIT50 kodu 30 toplamda sonucu 0 altına indirmez ve sonuç 0 olur | passed |
| cartTotal > SABIT50 kodu tam 50 toplamda sonucu 0 yapar | passed |
| cartTotal > YUZDE10 kodu 1000 toplamından 100 düşer ve sonuç 900 olur | passed |
| cartTotal > YUZDE10 kodu 9 toplamından 0 düşer ve sonuç 9 olur | passed |
| cartTotal > YUZDE10 kodu 995 toplamından onda birin aşağı yuvarlanmışı olan 99 düşer ve sonuç 896 olur | passed |
| cartTotal > bilinmeyen kod FOO için UnknownCodeError fırlatılır | passed |
| cartTotal > boş sepetin toplamı 0 dır | passed |
| cartTotal > fırlatılan UnknownCodeError bir Error örneğidir | passed |
| cartTotal > kod undefined ise toplam aynen döner | passed |
| cartTotal > kod verilmezse toplam aynen döner | passed |
| cartTotal > küçük harfli yuzde10 bilinmeyen kod sayılır ve UnknownCodeError fırlatılır | passed |
| cartTotal > qty -1 ise RangeError fırlatılır | passed |
| cartTotal > qty 0 ise RangeError fırlatılır | passed |
| cartTotal > qty 1 (pozitif tam sayının en küçüğü) kabul edilir ve toplam price olur | passed |
| cartTotal > qty 1.5 ise RangeError fırlatılır | passed |
| cartTotal > toplam her kalemin price*qty toplamıdır | passed |
