# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts49be08807537).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestRoundTrip > Unshift(Shift(t, k), k) her metin ve k için t'ye eşittir | passed |
| TestShift > Shift Z'den sonra A'ya, z'den sonra a'ya sarar: XYZ ve xyz, k=3 ile ABC ve abc olur | passed |
| TestShift > Shift büyük ve küçük harf durumunu korur: Hello, k=13 ile Uryyb olur | passed |
| TestShift > Shift harfleri k kadar ileri kaydırır: abc, k=1 ile bcd olur | passed |
| TestShift > Shift k=-27 ile k=-1 aynı sonucu verir: bcd, k=-27 ile abc olur | passed |
| TestShift > Shift k=0 iken metni değiştirmez: 'Hello, World!' aynı kalır | passed |
| TestShift > Shift k=26 ve k=-26 iken metni değiştirmez: Hello aynı kalır | passed |
| TestShift > Shift k=27 ile k=1 aynı sonucu verir: abc, k=27 ile bcd olur | passed |
| TestShift > Shift math.MinInt ve math.MaxInt için mod 26 sonucunu verir: a, MinInt ile s, MaxInt ile h olur | passed |
| TestShift > Shift negatif k'yı doğru uygular: abc, k=-1 ile zab olur | passed |
| TestShift > Shift İngilizce harf olmayan karakterleri değiştirmez: 'a1 b-2!é', k=1 ile 'b1 c-2!é' olur | passed |
| TestUnshift > Unshift A'dan önce Z'ye, a'dan önce z'ye sarar: ABC k=3 ile XYZ, abc k=1 ile zab olur | passed |
| TestUnshift > Unshift Shift'in tersidir: Uryyb, k=13 ile Hello olur | passed |
| TestUnshift > Unshift harf olmayan karakterleri ve harf durumunu korur: 'b1 c-2!é', k=1 ile 'a1 b-2!é' olur | passed |
| TestUnshift > Unshift negatif ve 26'dan büyük k için Shift'in tersini verir: zab k=-27 ile abc, abc k=27 ile zab olur | passed |
