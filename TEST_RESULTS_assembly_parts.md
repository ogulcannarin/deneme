# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `assembly_parts_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts829f47a1146b).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 44 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCatalog > AddAssembly adet 0 olan bilesene ErrInvalid dondurur | passed |
| TestCatalog > AddAssembly adet 1 olan bileseni kabul eder | passed |
| TestCatalog > AddAssembly bos ada ErrInvalid dondurur | passed |
| TestCatalog > AddAssembly bos bilesen haritasina ErrInvalid dondurur | passed |
| TestCatalog > AddAssembly dolayli dongu olusturan tanima ErrCycle dondurur | passed |
| TestCatalog > AddAssembly kendisini bileşen olarak iceren tanima ErrCycle dondurur | passed |
| TestCatalog > AddAssembly tanimsiz bileseni kabul eder ve sonra tanimlanan parca ile calisir | passed |
| TestCatalog > AddAssembly verilen bilesen haritasini kopyalar | passed |
| TestCatalog > AddAssembly zaten tanimli ada ErrInvalid dondurur | passed |
| TestCatalog > AddRaw birim maliyet 0 iken kabul edilir | passed |
| TestCatalog > AddRaw bos ada ErrInvalid dondurur | passed |
| TestCatalog > AddRaw negatif birim maliyete ErrInvalid dondurur | passed |
| TestCatalog > AddRaw tanimlanan ham parcayi Names listesine ekler | passed |
| TestCatalog > AddRaw zaten tanimli ada ErrInvalid dondurur | passed |
| TestCatalog > Basarisiz AddAssembly katalogu degistirmez | passed |
| TestCatalog > Basarisiz AddRaw katalogu degistirmez | passed |
| TestCatalog > Names tum ham parca ve montajlari alfabetik sirayla dondurur | passed |
| TestCatalog > NewCatalog ile olusan bos katalogun Names sonucu bos | passed |
| TestPlanning > Derin 40 seviyeli paylasimli urun MaxBuildable sonucunu aninda hesaplar | passed |
| TestPlanning > Derin 40 seviyeli paylasimli urun RawNeeds sonucunu aninda hesaplar | passed |
| TestPlanning > MaxBuildable bos veya nil stokla 0 dondurur | passed |
| TestPlanning > MaxBuildable ham parca icin ErrInvalid, tanimsiz ad icin ErrUnknownPart dondurur | passed |
| TestPlanning > MaxBuildable hazir alt montajlari once kullanir | passed |
| TestPlanning > MaxBuildable kendi adindaki stogu saymaz | passed |
| TestPlanning > MaxBuildable stokla yapilabilecek en fazla adedi dondurur | passed |
| TestPlanning > MaxBuildable tam stok siniri kadar adedi kabul eder ve bir fazlasini kabul etmez | passed |
| TestPlanning > MaxBuildable verilen stok haritasini degistirmez | passed |
| TestPlanning > RawNeeds ayni alt montaj birden fazla yoldan gelirse miktarlari toplar | passed |
| TestPlanning > RawNeeds ham parca icin {ad: qty} dondurur | passed |
| TestPlanning > RawNeeds ic ice montajlari toplam ham parcaya acar | passed |
| TestPlanning > RawNeeds icerideki tanimsiz parca icin ErrUnknownPart dondurur | passed |
| TestPlanning > RawNeeds montaj adedini bilesenlerle carpar | passed |
| TestPlanning > RawNeeds qty 0 ve negatif qty icin ErrInvalid dondurur, tanimsiz ad olsa bile | passed |
| TestPlanning > RawNeeds tanimsiz ad icin ErrUnknownPart dondurur | passed |
| TestPlanning > Shortage ham parca adi icin ErrInvalid, qty 0 icin ErrInvalid, tanimsiz ad icin ErrUnknownPart dondurur | passed |
| TestPlanning > Shortage hazir alt montaji once kullanir, sadece kalanini uretir | passed |
| TestPlanning > Shortage kendi adindaki stogu hesaba katmaz | passed |
| TestPlanning > Shortage tam karsilanan parcalari sonuca koymaz | passed |
| TestPlanning > Shortage verilen stok haritasini degistirmez | passed |
| TestPlanning > Shortage yalnizca eksik ham parcalari dondurur | passed |
| TestPlanning > Shortage yetersiz hazir alt montajdan kalan kismi uretir | passed |
| TestPlanning > TotalCost ic ice montaj ve ham parca icin dogru maliyeti dondurur | passed |
| TestPlanning > TotalCost montaj icin ham parca miktarlarinin maliyet toplamini dondurur | passed |
| TestPlanning > TotalCost qty 0 icin ErrInvalid, tanimsiz ad icin ErrUnknownPart dondurur | passed |
