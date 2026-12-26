# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `otobus_saati_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts5603d654b461).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestNextBus > 00:00 ve 23:59 sınır saatleri HH:MM olarak geçerlidir | passed |
| TestNextBus > 23:59 kalkışı 24 saat biçiminde geçerli kabul edilir ve 1 dakika sonra döner | passed |
| TestNextBus > HH:MM biçiminde olmayan kalkış saati ErrInvalid hatası verir ve kalkış dönmez | passed |
| TestNextBus > HH:MM biçiminde olmayan şimdi saati ErrInvalid hatası verir ve kalkış dönmez | passed |
| TestNextBus > boş kalkış listesi ErrInvalid hatası verir ve kalkış dönmez | passed |
| TestNextBus > bugün kalkış yoksa ertesi günün ilk otobüsü ve gece yarısını aşan dakika sayımı döner | passed |
| TestNextBus > gece yarısına 1 dakika kala 00:00 kalkışı 1 dakika sonra döner | passed |
| TestNextBus > gece yarısını aşan durumda dakika sayımı doğrudur (23:05 den 00:10 a 65 dakika) | passed |
| TestNextBus > kalkış listesi sırasız olsa da en erken sonraki saat seçilir | passed |
| TestNextBus > tam o anki saatteki kalkış atlanır ve bir sonraki kalkış seçilir | passed |
| TestNextBus > şimdi 00:00 iken 00:00 atlanır ve 00:01 kalkışı 1 dakika sonra seçilir | passed |
| TestNextBus > şimdi ile tek kalkış aynı saatteyse ertesi günün aynı saatteki kalkışı 1440 dakika sonra döner | passed |
| TestNextBus > şimdiden sonraki ilk kalkış seçilir ve dakika farkı verilir | passed |
