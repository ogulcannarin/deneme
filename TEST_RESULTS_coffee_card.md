# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `coffee_card.test.ts`, the acceptance suite the task owner approved before any code was written (tsf438345a3522).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| geçerlilik süresi ve puan sorgusu > boş kartta level bronz ve points sıfırdır | passed |
| geçerlilik süresi ve puan sorgusu > d gününde kazanılan puan d+89 gününde geçerlidir | passed |
| geçerlilik süresi ve puan sorgusu > d gününde kazanılan puan d+90 gününde silinir | passed |
| geçerlilik süresi ve puan sorgusu > points farklı günlerde kazanılan puanları süreleriyle toplar | passed |
| girdi doğrulama > başarısız purchase kartı değiştirmez | passed |
| girdi doğrulama > başarısız redeem puanları değiştirmez | passed |
| girdi doğrulama > purchase negatif tutarla CardError verir | passed |
| girdi doğrulama > purchase sıfır tutarla CardError verir | passed |
| girdi doğrulama > purchase tam sayı olmayan tutarla CardError verir | passed |
| gün sırası > aynı güne yapılan çağrılara izin verilir | passed |
| gün sırası > başarılı okuma çağrısı günü ilerletir, sonraki geri gün CardError verir | passed |
| gün sırası > hata veren çağrı güne sayılmaz: 7. günde hatalı çağrıdan sonra 6. gün kabul edilir | passed |
| gün sırası > level geri giden günle CardError verir | passed |
| gün sırası > points geri giden günle CardError verir | passed |
| gün sırası > purchase geri giden günle CardError verir | passed |
| gün sırası > redeem geri giden günle CardError verir ve puanları değiştirmez | passed |
| harcama > redeem 20 puandan az istenirse CardError verir | passed |
| harcama > redeem 30 puan için 1500 kuruş döner | passed |
| harcama > redeem en eski kazanılan puanları önce harcar | passed |
| harcama > redeem geçerli puandan fazlasını istenirse CardError verir | passed |
| harcama > redeem kısmi bir partiden doğru harcar | passed |
| harcama > redeem negatif puan ile CardError verir | passed |
| harcama > redeem puan başına 50 kuruş indirim verir | passed |
| harcama > redeem süresi dolmuş puanları saymaz | passed |
| harcama > redeem tam sayı olmayan puan ile CardError verir | passed |
| satın alma ve puan > 1000 ve 1999 kuruş bronzda 1 puan verir | passed |
| satın alma ve puan > 29 gün sonraki alışverişte eski alışveriş pencere içindedir ve 2 puan verir | passed |
| satın alma ve puan > 30 gün sonraki alışverişte eski alışveriş pencere dışındadır ve 1 puan verir | passed |
| satın alma ve puan > 999 kuruşluk alışveriş puan vermez | passed |
| satın alma ve puan > harcama yapılması seviyeyi değiştirmez | passed |
| satın alma ve puan > pencere gün-29 dahildir: 29 gün sonra hâlâ gümüş, 30 gün sonra bronz | passed |
| satın alma ve puan > purchase 1 kuruşluk tutar geçerlidir ve 0 puan verir | passed |
| satın alma ve puan > purchase seviyesi bu alışveriş eklenmeden önceki seviyedir | passed |
| satın alma ve puan > toplam 19999 iken seviye bronz kalır, 1000 kuruş yine 1 puan verir ve sonra gümüş olur | passed |
| satın alma ve puan > toplam 49999 iken seviye gümüş, sonraki 1000 kuruş 2 puan verir ve toplam 50000 üstü altın olur | passed |
| satın alma ve puan > önceki seviye altın iken 1000 kuruş 3 puan verir | passed |
| satın alma ve puan > örnek: 0. gün 20000 alışveriş 20 puan verir, aynı gün ardından 1000 alışveriş 2 puan verir | passed |
