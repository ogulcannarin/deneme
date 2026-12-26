# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `yakin_sube_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts09f0aa112155).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestSubelerMenzilde > Her sonuç şubeyi ve konumdan uzaklığını taşır | passed |
| TestSubelerMenzilde > Hiçbir şube yarıçap içinde değilse boş dilim döner | passed |
| TestSubelerMenzilde > Mesafesi tam yarıçapa eşit olan şube dahil edilir | passed |
| TestSubelerMenzilde > Mesafesi yarıçapın hemen üstünde olan şube dahil edilmez | passed |
| TestSubelerMenzilde > Sonuçlar en yakından en uzağa sıralanır | passed |
| TestSubelerMenzilde > SubelerMenzilde girdi listesini değiştirmez | passed |
| TestSubelerMenzilde > Yarıçap içindeki bütün şubeler döner ve dışarıdakiler dönmez | passed |
| TestUzaklik > Uzaklik iki noktanın kuş uçuşu uzaklığını km cinsinden verir | passed |
| TestUzaklik > Uzaklik sıra bağımsızdır: iki nokta yer değiştirince sonuç aynıdır | passed |
| TestYakinSube > Boş şube listesinde EnYakinSube product.ErrBosListe hatası döndürür | passed |
| TestYakinSube > En yakın şubenin Mesafe alanı konumdan o şubeye kuş uçuşu uzaklığıdır (km) | passed |
| TestYakinSube > En yakın şubenin adı, verilen konuma en küçük kuş uçuşu uzaklığa sahip şube olarak döner | passed |
| TestYakinSube > EnYakinSube girdi listesini değiştirmez | passed |
| TestYakinSube > Tek şubeli listede o şube döner | passed |
