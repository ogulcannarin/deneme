# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `kira_artisi_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts3c49a7bd1b49).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestRentInMonth > Artışlar bileşiktir: ikinci yılın kirası birinci yılın kirasına ikinci oranın uygulanmasıyla bulunur ( | passed |
| TestRentInMonth > Bir tam yıl geçmiş ama hiç oran verilmemişse ErrNotEnoughRates döner | passed |
| TestRentInMonth > Hiç oran verilmediğinde ilk sözleşme yılı içinde kira başlangıç kirasıdır | passed |
| TestRentInMonth > Kira kuruşa yuvarlanmaz: 1001 kira %0.125 artışla 1002.25125 olur | passed |
| TestRentInMonth > Oran yüzde olarak alınır: 25 değeri %25 artış demektir, 1000 kira 1250 olur | passed |
| TestRentInMonth > Sözleşme ayında bir yıl sonra kira ilk oranla artar: 1000 kira, %20 ile 1200 olur | passed |
| TestRentInMonth > Sözleşme ayında kira başlangıç kirasına eşittir | passed |
| TestRentInMonth > Sözleşme ayından önceki ayda (bir ay kala) artış yoktur | passed |
| TestRentInMonth > Sıfır oranlı artış kirayı değiştirmez | passed |
| TestRentInMonth > Tam yıl sayısı iki iken üçüncü oran uygulanmaz (2027-02 için 1380) | passed |
| TestRentInMonth > Örnek: oranlar [20, 15, 10], sözleşme 2024-03 iken 2028-06 (5. yıl) için ErrNotEnoughRates döner | passed |
| TestRentInMonth > Üç oranın kapsadığı son ay 2028-02 hesaplanır (1518 döner) | passed |
| TestRentInMonth > Üç oranın kapsamadığı ilk ay 2028-03 için ErrNotEnoughRates döner | passed |
| TestRentInMonth > Üç tam yıl sonra kira üç oranın bileşik sonucudur (1380 * 1.10 = 1518) | passed |
| TestRentInMonth > İki artış arasındaki aylarda kira önceki yılın kirasında kalır (2026-02 için 1200) | passed |
| TestTotalPaid > 2024-03 ile 2025-03 arası 13 ay: 12 * 1000 + 1200 = 13200 | passed |
| TestTotalPaid > 2024-03 ile 2027-03 arası 44478 döner (42960 + 1518) | passed |
| TestTotalPaid > Aralık oran sayısının kapsamadığı bir aya ulaşırsa ErrNotEnoughRates döner | passed |
| TestTotalPaid > Başlangıç ve bitiş aynı ay olduğunda yalnız o ayın kirası döner | passed |
| TestTotalPaid > Oranların yettiği aralıkta toplam hata vermeden hesaplanır: 2024-03 ile 2027-02 arası 42960 | passed |
| TestTotalPaid > Toplam aylık kiraların tam toplamıdır, aylık kira kuruşa yuvarlanmaz: 2025-03 ve 2025-04 için 2 * 1002.2 | passed |
| TestTotalPaid > İki uç ay da dahildir: 2024-03 ile 2025-02 arası 12 ay * 1000 = 12000 | passed |
