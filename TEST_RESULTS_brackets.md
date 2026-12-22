# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `brackets.test.ts`, the acceptance suite the task owner approved before any code was written (tsf7488038869e).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 31 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| isBalanced > (){ durumunda false döner | passed |
| isBalanced > 1000 seviye iç içe doğru parantezler true döner | passed |
| isBalanced > [(]) durumunda false döner | passed |
| isBalanced > art arda doğru kapanan parantezler true döner | passed |
| isBalanced > açılışı olmayan ) durumunda false döner | passed |
| isBalanced > açılışı olmayan ] durumunda false döner | passed |
| isBalanced > açılışı olmayan } durumunda false döner | passed |
| isBalanced > boşluk ve satır sonu karakterleri yok sayılır | passed |
| isBalanced > bracket içermeyen metin true döner | passed |
| isBalanced > eksik kapanış (() durumunda false döner | passed |
| isBalanced > fazla kapanış ()) durumunda false döner | passed |
| isBalanced > harflerin arasındaki parantezler doğru kapanırsa true döner | passed |
| isBalanced > iç içe doğru kapanan parantezler true döner | passed |
| isBalanced > kapanmamış ( durumunda false döner | passed |
| isBalanced > kapanmamış [ durumunda false döner | passed |
| isBalanced > kapanmamış bir parantez varken ())( durumunda false döner | passed |
| isBalanced > kapanmamış { durumunda false döner | passed |
| isBalanced > kapanıştan önce açılış }{ durumunda false döner | passed |
| isBalanced > karışık iç içe parantezler true döner | passed |
| isBalanced > metin boş ise true döner | passed |
| isBalanced > parantez dışındaki karakterler arasında geçerli çiftler true döner | passed |
| isBalanced > parantez dışındaki karakterler sonucu değiştirmez | passed |
| isBalanced > parantez dışındaki karakterler varken eşleşmeyen parantez false döner | passed |
| isBalanced > sırası bozuk ([)] durumunda false döner | passed |
| isBalanced > sırası bozuk {[}] durumunda false döner | passed |
| isBalanced > tek bir () [] {} çifti true döner | passed |
| isBalanced > tek bir eksik kapanış 1000 seviyelik derin metinde false döner | passed |
| isBalanced > yanlış tür ile kapanan ( ] durumunda false döner | passed |
| isBalanced > yanlış tür ile kapanan ( } durumunda false döner | passed |
| isBalanced > yanlış tür ile kapanan [ ) durumunda false döner | passed |
| isBalanced > yanlış tür ile kapanan { ) durumunda false döner | passed |
