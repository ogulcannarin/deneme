# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_memory_orders.test.ts`, the acceptance suite the task owner approved before any code was written (ts2592f9caa2e8).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| bellek içi sipariş deposu > add dönen siparişte müşteri ve toplam verilen değerlerdir | passed |
| bellek içi sipariş deposu > add'den dönen sipariş de kopyadır: değiştirmek depodaki siparişi etkilemez | passed |
| bellek içi sipariş deposu > cancel 'new' durumundaki siparişi 'cancelled' yapar ve true döner | passed |
| bellek içi sipariş deposu > cancel bilinmeyen id için false döner ve mevcut siparişi değiştirmez | passed |
| bellek içi sipariş deposu > cancel yalnız verilen siparişi iptal eder, diğer siparişler 'new' kalır | passed |
| bellek içi sipariş deposu > cancel zaten iptal edilmiş siparişte false döner ve sipariş iptal kalır | passed |
| bellek içi sipariş deposu > get bilinmeyen id için undefined döner | passed |
| bellek içi sipariş deposu > get eklenen siparişi id ile döner | passed |
| bellek içi sipariş deposu > get'ten dönen sipariş kopyadır: değiştirmek depodaki siparişi etkilemez | passed |
| bellek içi sipariş deposu > id'ler 1'den başlar ve her yeni siparişte bir artar | passed |
| bellek içi sipariş deposu > listByCustomer o müşterinin siparişlerini ekleme sırasıyla döner | passed |
| bellek içi sipariş deposu > listByCustomer siparişi olmayan müşteri için boş dizi döner | passed |
| bellek içi sipariş deposu > listByCustomer'dan dönen siparişler kopyadır: değiştirmek depodaki siparişi etkilemez | passed |
| bellek içi sipariş deposu > müşteri adı tam eşleşmeyle karşılaştırılır: 'Ali' ve 'ali' farklı müşterilerdir | passed |
| bellek içi sipariş deposu > yeni bir depo id'leri yeniden 1'den başlatır | passed |
| bellek içi sipariş deposu > yeni eklenen sipariş durumu 'new' olarak döner | passed |
