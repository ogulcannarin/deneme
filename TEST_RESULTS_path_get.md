# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts0db547d8b10b).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 23 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| değer okuma > anahtarlar ve dizi indeksleri birlikte zincirlenir: a.b[0].c | passed |
| değer okuma > anahtarlarda harf, rakam, _ ve $ kullanılabilir | passed |
| değer okuma > bir anahtardan sonra birden fazla [n] art arda uygulanır | passed |
| değer okuma > boş dizide [0] undefined döner | passed |
| değer okuma > indeks uzunluk-1 ise eleman döner, uzunluğa eşitse undefined döner | passed |
| değer okuma > nokta ile ayrılmış anahtarlar iç içe değeri döndürür | passed |
| değer okuma > son değer 0 ise olduğu gibi 0 döner | passed |
| değer okuma > son değer null ise null döner | passed |
| değer okuma > yol [0] ile başlayabilir ve dizinin ilk elemanını döndürür | passed |
| değer okuma > çok basamaklı indeks [10] baş sıfırsız olarak okunur | passed |
| eksik değer > dizi olmayan nesneye indeks uygulamak undefined döner | passed |
| eksik değer > dizi olmayan string üzerinde indeks undefined döner | passed |
| eksik değer > null kök üzerinde yol undefined döner | passed |
| eksik değer > null üzerinde ilerlemek undefined döner | passed |
| eksik değer > olmayan anahtar undefined döner | passed |
| eksik değer > primitif kök üzerinde anahtar undefined döner | passed |
| eksik değer > undefined üzerinde ilerlemek undefined döner | passed |
| hatalı yol > baş sıfırlı indeks [01] RangeError fırlatır | passed |
| hatalı yol > boş anahtar RangeError fırlatır: başta nokta, ardışık nokta, sonda nokta | passed |
| hatalı yol > boş yol RangeError fırlatır | passed |
| hatalı yol > kapanmamış [ RangeError fırlatır | passed |
| hatalı yol > negatif indeks [-1] RangeError fırlatır | passed |
| hatalı yol > sayı olmayan indeks [a] RangeError fırlatır | passed |
