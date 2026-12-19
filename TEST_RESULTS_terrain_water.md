# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `terrain_water_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsec449e4396dd).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestGroup > 4x5 örüntü haritada havza büyüklükleri toplamı hücre sayısı 20 eder ve azalan sıralıdır | passed |
| TestGroup > 500x500 harita, kenarı 9 ve merkezi 0 olan: tutulan su 9 olur | passed |
| TestGroup > 500x500 örüntü haritada havza büyüklükleri toplamı 250000 eder ve azalan sıralıdır | passed |
| TestGroup > [[1,2,1]] için Basins [2,1] döner, orta hücrenin suyu sola gider | passed |
| TestGroup > [[9,9,2,9,9],[9,3,1,7,9],[9,9,9,9,9]] haritada tutulan su 1 olur | passed |
| TestGroup > boş harita, boş satır ve farklı uzunluklu satırlar TrappedWater için ErrMap ve 0 döndürür | passed |
| TestGroup > düz arazide her hücre ayrı bir çukurdur: [[2,2],[2,2]] için Basins [1,1,1,1] döner | passed |
| TestGroup > eşit en alçak komşuda öncelik yukarı, sol, sağ, aşağı: [[9,1,9],[1,5,1],[9,1,9]] için havzalar [4,2,2,1] olu | passed |
| TestGroup > geçersiz harita için WaterLevels ve Basins da ErrMap döndürür ve sonuç nil olur | passed |
| TestGroup > iç hücre alçak iç geçit üzerinden kenardaki 2 çıkışına bağlanır: seviye grid [[9,9,2,9,9],[9,3,2,7,9],[9,9,9 | passed |
| TestGroup > kenar hücrelerin seviyesi kendi yüksekliğidir ve 3x4 sonuç girdiyle aynı boyuttadır: [[1,2,3,4],[5,2,9,6],[7 | passed |
| TestGroup > komşuluk dörtyönlüdür: [[1,3,1],[3,0,3],[1,3,1]] için çapraz komşular sayılmaz ve su 3 olur | passed |
| TestGroup > negatif yükseklikler normal işlenir: [[-1,-1,-1],[-1,-5,-1],[-1,-1,-1]] için su 4 olur | passed |
| TestGroup > negatif yüksekliklerle [[-1,-3,-1]] için Basins [3] döner | passed |
| TestGroup > satırları {1,2,1} olan tek satırlık haritada tutulan su 0 olur | passed |
| TestGroup > tek hücreli [[5]] haritada su 0, seviye 5, tek havza [1] döner | passed |
| TestGroup > örnek 3x3 haritada TrappedWater 3 döner | passed |
| TestGroup > örnek 3x3 haritada havza büyüklükleri [5,1,1,1,1] olur | passed |
| TestGroup > örnek 3x3 haritada seviyeler kenar yükseklikleri ve merkezde 3 olur: [[3,3,3],[3,3,3],[3,3,2]] | passed |
| TestGroup > üç fonksiyon da girdi ızgarasını değiştirmez | passed |
