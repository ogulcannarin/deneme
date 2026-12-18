# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_memory_orders.test.ts`, the acceptance suite the task owner approved before any code was written (ts480fc7cbd80b).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| InMemoryOrders > add her yeni siparişte id değerini bir artırır: 1, 2, 3 | passed |
| InMemoryOrders > add ile dönen siparişi değiştirmek depodaki siparişi değiştirmez | passed |
| InMemoryOrders > add ilk siparişe id 1 verir, müşteri ve toplamı saklar ve durumu new yapar | passed |
| InMemoryOrders > cancel bilinmeyen id için false döner ve diğer siparişleri değiştirmez | passed |
| InMemoryOrders > cancel yeni siparişi iptal eder, true döner ve get durumu cancelled gösterir | passed |
| InMemoryOrders > cancel zaten iptal edilmiş siparişte false döner ve durum cancelled kalır | passed |
| InMemoryOrders > get bilinmeyen id için undefined döner (id 0 ve var olmayan id) | passed |
| InMemoryOrders > get ile dönen siparişi değiştirmek depodaki siparişi değiştirmez | passed |
| InMemoryOrders > get verilen id nin siparişini müşteri, toplam ve durum bilgisiyle döner | passed |
| InMemoryOrders > listByCustomer bir müşterinin siparişlerini ekleme sırasıyla döner | passed |
| InMemoryOrders > listByCustomer ile dönen siparişleri değiştirmek depodaki siparişleri değiştirmez | passed |
| InMemoryOrders > listByCustomer siparişi olmayan müşteri için boş dizi döner | passed |
| InMemoryOrders > listByCustomer yalnız istenen müşterinin siparişlerini içerir | passed |
