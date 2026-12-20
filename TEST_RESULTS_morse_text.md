# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `morse_text_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts79f1ff04655f).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestDecode > bos kod icin bos metin ve nil hata doner | passed |
| TestDecode > kelime ayiricisi bosluk-egik cizgi-bosluk kelimeleri tek bosluklu metne cevirir | passed |
| TestDecode > tanimadigi Morse kodu ErrUnknownCode hatasi verir ve sonuc bostur | passed |
| TestDecode > tek kod .- degerini A harfine cevirir | passed |
| TestDecode > tum harf kodlari buyuk harf olarak cozulur | passed |
| TestDecode > tum rakam kodlari 0 ile 9 olarak cozulur | passed |
| TestEncode > Turkce harf s-cedilli taninmayan karakter olarak ErrUnknownChar hatasi verir | passed |
| TestEncode > bos metin icin bos metin ve nil hata doner | passed |
| TestEncode > harfler arasinda tek bosluk, kelimeler arasinda bosluk-egik cizgi-bosluk ayiricisi kullanilir | passed |
| TestEncode > kucuk ve buyuk harf ayni Morse ciktisini verir | passed |
| TestEncode > taninmayan karakter ünlem isareti hata olarak ErrUnknownChar dondurur ve sonuc bostur | passed |
| TestEncode > tek harf A .- olarak kodlanir | passed |
| TestEncode > tum Ingilizce harfler standart uluslararasi Morse kodlariyla kodlanir | passed |
| TestEncode > tum rakamlar 0 ile 9 standart Morse kodlariyla kodlanir | passed |
| TestRoundTrip > Encode edilen metin Decode ile buyuk harfli ayni metne geri doner | passed |
| TestRoundTrip > bos metin Encode ve Decode ile bos metin olarak kalir | passed |
