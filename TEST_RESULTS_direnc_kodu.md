# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `direnc_kodu_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsd67b9214bd81).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestDecode > altın çarpanı 0,1 ve gümüş çarpanı 0,01 uygular | passed |
| TestDecode > beş bant (kahverengi, siyah, siyah, kırmızı, kahverengi) 10000 Ω verir | passed |
| TestDecode > beş bantta üç basamak sırayla okunur (kırmızı, yeşil, mavi, siyah, kahverengi) 256 Ω verir | passed |
| TestDecode > dört bant (sarı, mor, kırmızı, altın) 4700 Ω verir | passed |
| TestDecode > her basamak rengi 0 ile 9 arasındaki değeri verir (dört bant, çarpan siyah) | passed |
| TestDecode > çarpan renkleri siyah=1, kahverengi=10 ... beyaz=10^9 olarak uygulanır | passed |
| TestErrors > altı bant ErrBandCount hatası verir | passed |
| TestErrors > altın rengi basamak bandında ErrUnknownColor hatası verir | passed |
| TestErrors > bilinmeyen basamak rengi ErrUnknownColor hatası verir | passed |
| TestErrors > bilinmeyen tolerans rengi ErrUnknownColor hatası verir | passed |
| TestErrors > bilinmeyen çarpan rengi ErrUnknownColor hatası verir | passed |
| TestErrors > hiç bant verilmezse ErrBandCount hatası verir | passed |
| TestErrors > üç bant ErrBandCount hatası verir | passed |
| TestErrors > İngilizce renk adı (red) kabul edilmez ve ErrUnknownColor hatası verir | passed |
| TestText > 0,01 Ω virgüllü ondalıkla yazılır | passed |
| TestText > 0,1 Ω virgüllü ondalıkla yazılır | passed |
| TestText > 1000 Ω tam olarak 1 kΩ yazılır, sondaki sıfırlar yazılmaz | passed |
| TestText > 10000 Ω 10 kΩ yazılır (beş bant) | passed |
| TestText > 1000000 Ω tam olarak 1 MΩ yazılır | passed |
| TestText > 2200000 Ω 2,2 MΩ yazılır | passed |
| TestText > 470 Ω, Ω birimi ile yazılır | passed |
| TestText > 4700 Ω 4,7 kΩ yazılır (virgüllü ondalık) | passed |
| TestText > 999 Ω, kΩ'e çevrilmez (beş bant) | passed |
| TestTolerance > beş bantta tolerans son bantan okunur (kahverengi yüzde 1) | passed |
| TestTolerance > tolerans rengi altın yüzde 5 verir (dört bant) | passed |
| TestTolerance > tolerans rengi gri yüzde 0,05 verir (dört bant) | passed |
| TestTolerance > tolerans rengi gümüş yüzde 10 verir (dört bant) | passed |
| TestTolerance > tolerans rengi kahverengi yüzde 1 verir (dört bant) | passed |
| TestTolerance > tolerans rengi kırmızı yüzde 2 verir (dört bant) | passed |
| TestTolerance > tolerans rengi mavi yüzde 0,25 verir (dört bant) | passed |
| TestTolerance > tolerans rengi mor yüzde 0,1 verir (dört bant) | passed |
| TestTolerance > tolerans rengi yeşil yüzde 0,5 verir (dört bant) | passed |
