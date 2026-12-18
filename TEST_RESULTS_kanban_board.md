# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `kanban_board.test.ts`, the acceptance suite the task owner approved before any code was written (ts3aea6448cb37).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 49 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| addCard > başarısız addCard kart numarası tüketmez | passed |
| addCard > boş başlık BoardError verir | passed |
| addCard > ilk sütun sınırındayken addCard WipLimitError verir | passed |
| addCard > kartı ilk sütuna ekler ve C1 kimliğini döner | passed |
| addCard > kimlikleri C1, C2, C3 sırasıyla artan olarak üretir | passed |
| addCard > reddedilen addCard ilk sütunu değiştirmez | passed |
| bir hata fırlatan çağrı panoyu değiştirmez > reddedilen move hiçbir sütunu veya geçmişi değiştirmez | passed |
| block ve unblock > boş gerekçeyle block BoardError verir | passed |
| block ve unblock > boş gerekçeyle reddedilen block kartı engellemez | passed |
| block ve unblock > engeli kaldırılan kart tekrar taşınabilir | passed |
| block ve unblock > engellenen kart sütununda kalır | passed |
| block ve unblock > engelli olmayan kartın engelini kaldırmak BoardError verir | passed |
| block ve unblock > reddedilen block panodaki gerekçeyi değiştirmez | passed |
| block ve unblock > zaten engelli kartı yeniden engellemek BoardError verir | passed |
| blocked > engeli kaldırılan kart listeden çıkar | passed |
| blocked > engelli kartları kart numarasına göre sayısal artan sırada listeler | passed |
| blocked > engelli kartın kimliğini ve gerekçesini listeler | passed |
| blocked > hiçbir kart engelli değilken boş liste döner | passed |
| column > bilinmeyen sütun adı BoardError verir | passed |
| column > sütundaki kartları giriş sırasıyla döner | passed |
| history > geçmiş ziyaret edilen sütunları ilk sütundan başlayarak sırayla verir | passed |
| history > yeni kartın geçmişi yalnızca ilk sütundur | passed |
| kurulum > WipLimitError bir BoardError alt sınıfıdır | passed |
| kurulum > boş sütun adı BoardError verir | passed |
| kurulum > en az bir sütun olmadan kurulum BoardError verir | passed |
| kurulum > wipLimit -1 olduğunda BoardError verir | passed |
| kurulum > wipLimit 0 olduğunda BoardError verir | passed |
| kurulum > wipLimit 1 kabul edilir ve ikinci kart WipLimitError verir | passed |
| kurulum > wipLimit 1.5 olduğunda BoardError verir | passed |
| kurulum > wipLimit verilmeyen sütun sınırsızdır | passed |
| kurulum > yinelenen sütun adı BoardError verir | passed |
| move > aynı sütuna taşıma BoardError verir | passed |
| move > bilinmeyen hedef sütun BoardError verir | passed |
| move > bilinmeyen kart BoardError verir | passed |
| move > bitişik olmayan sütuna taşıma BoardError verir | passed |
| move > engelli kart hedef sütunun sınırına sayılır | passed |
| move > engelli kart sınırı dolu hedefe taşınırsa BoardError verir, WipLimitError değil | passed |
| move > engelli kart taşınamaz ve BoardError verir | passed |
| move > kartı sağdaki bitişik sütuna taşır | passed |
| move > kartı soldaki bitişik sütuna taşır | passed |
| move > son sütundaki kart taşınamaz ve BoardError verir | passed |
| move > sınırı dolu sütundan kart çıkarmak serbesttir; yalnız hedef sınırı kontrol edilir | passed |
| move > taşınan kart hedef sütunun sonuna eklenir | passed |
| move > örnek: üç kart eklenip ikisi doing e taşındıktan sonra üçüncüsünü taşımak WipLimitError verir | passed |
| setWipLimit > null sınırı sınırsız yapar | passed |
| setWipLimit > reddedilen setWipLimit sınırı değiştirmez | passed |
| setWipLimit > sınır artırılınca daha fazla kart sığar | passed |
| setWipLimit > sınırı mevcut kart sayısına eşit yapmak kabul edilir ve sınır uygulanır | passed |
| setWipLimit > sınırı mevcut kart sayısının altına çekmek WipLimitError verir | passed |
