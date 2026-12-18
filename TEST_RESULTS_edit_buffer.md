# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `edit_buffer.test.ts`, the acceptance suite the task owner approved before any code was written (tsc46196877f96).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| backspace > arka arkaya backspace tek geri alma adımıdır | passed |
| backspace > backspace elde olandan fazlasını istediğinde eldeki kadar siler | passed |
| backspace > backspace imlecin sonrasındaki karakterleri silmez | passed |
| backspace > backspace n karakter siler | passed |
| backspace > backspace sonrası insert ayrı geri alma adımıdır | passed |
| backspace > backspace varsayılan olarak imlecin önündeki bir karakteri siler | passed |
| backspace > imleç başta iken backspace hiçbir şey yapmaz ve adım oluşturmaz | passed |
| insert > arka arkaya insert tek geri alma adımıdır | passed |
| insert > boş insert iki insert arasında grubu böler | passed |
| insert > insert boş metinle metni değiştirmez ve geri alma adımı oluşturmaz | passed |
| insert > insert imleçteki yere ekler ve imleci eklenen metnin sonuna taşır | passed |
| kurulum > metin verilmezse tampon boş ve imleç 0 olur | passed |
| kurulum > verilen metinle tampon kurulur ve imleç metnin sonunda başlar | passed |
| kurulum > yeni tamponda redo false döner | passed |
| kurulum > yeni tamponda undo false döner | passed |
| moveTo > moveTo 0 ve metin uzunluğunu kabul eder | passed |
| moveTo > moveTo aralık dışında RangeError fırlatır | passed |
| moveTo > moveTo geçerli konuma imleci taşır | passed |
| moveTo > moveTo insert grubunu böler | passed |
| moveTo > moveTo metni değiştirmez ve geri alma adımı oluşturmaz | passed |
| moveTo > moveTo tam sayı olmayan konumda RangeError fırlatır | passed |
| replaceAll > değişmeyen replaceAll insert grubunu böler | passed |
| replaceAll > replaceAll boş search için RangeError fırlatır | passed |
| replaceAll > replaceAll eşleşme yoksa 0 döner ve metni değiştirmez | passed |
| replaceAll > replaceAll geri alındığında eski metni ve imleci geri getirir | passed |
| replaceAll > replaceAll her zaman kendi başına bir geri alma adımıdır | passed |
| replaceAll > replaceAll imleci min(eski imleç, yeni uzunluk) yapar | passed |
| replaceAll > replaceAll search ile replacement aynıysa 0 döner | passed |
| replaceAll > replaceAll yinelemesi sonucu tekrar uygular | passed |
| replaceAll > replaceAll çakışmayan geçişleri soldan sağa değiştirir ve sayıyı döner | passed |
| undo ve redo > backspace yineleme yığınını temizler | passed |
| undo ve redo > değişmeyen replaceAll yineleme yığınını temizlemez | passed |
| undo ve redo > metni değiştiren replaceAll yineleme yığınını temizler | passed |
| undo ve redo > redo gruplamayı böler | passed |
| undo ve redo > undo imleci de geri getirir ve redo ileri alır | passed |
| undo ve redo > yeni düzenleme yineleme yığınını temizler | passed |
| undo ve redo > örnek senaryo beklenen metin ve imleçleri verir | passed |
