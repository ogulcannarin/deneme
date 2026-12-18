# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `grid_route.test.ts`, the acceptance suite the task owner approved before any code was written (ts5f876c7aeffd).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| GridError > E hiç yoksa iki fonksiyon da GridError fırlatır | passed |
| GridError > GridError sınıfı Error sınıfının alt sınıfıdır | passed |
| GridError > S hiç yoksa iki fonksiyon da GridError fırlatır | passed |
| GridError > bir portal harfi yalnız bir kez geçiyorsa GridError fırlatılır | passed |
| GridError > bir portal harfi üç kez geçiyorsa GridError fırlatılır | passed |
| GridError > birden fazla E varsa GridError fırlatılır | passed |
| GridError > birden fazla S varsa GridError fırlatılır | passed |
| GridError > boş harita için iki fonksiyon da GridError fırlatır | passed |
| GridError > büyük harf X tanınmayan karakterdir ve GridError fırlatır | passed |
| GridError > satır uzunlukları farklıysa iki fonksiyon da GridError fırlatır | passed |
| GridError > tanınmayan karakter ? için GridError fırlatılır | passed |
| reachableWithin > S9E haritasında budget 10 için E dahil sonuç 3 olur | passed |
| reachableWithin > açık 3x3 haritada budget 100 için sonuç 9 olur | passed |
| reachableWithin > budget 0 iken yalnız S sayılır; S.E haritasında sonuç 1 olur | passed |
| reachableWithin > budget 1 iken S ve bitişik nokta hücresi sayılır; S.E haritasında sonuç 2 olur | passed |
| reachableWithin > budget 2 iken E de sayılır; S.E haritasında sonuç 3 olur | passed |
| reachableWithin > duvarlar sayılmaz; S#E haritasında budget 100 için sonuç 1 olur | passed |
| reachableWithin > farklı hücreler bir kez sayılır; Sa# ##a ..E haritasında budget 100 için sonuç 6 olur | passed |
| reachableWithin > maliyeti budget değerini bir aşan hücre dahil edilmez; S9E budget 8 için sonuç 1 olur | passed |
| reachableWithin > maliyeti tam budget değerine eşit olan hücre dahil edilir; S9E budget 9 için sonuç 2 olur | passed |
| reachableWithin > portal eşi sayılır; Sa# ##a ..E haritasında budget 2 için sonuç 3, budget 3 için sonuç 4 olur | passed |
| reachableWithin > örnek haritada budget 6 için 9, budget 7 için 10 ve budget 10 için 11 sonucu döner | passed |
| shortestRoute > 200x200 açık haritada S köşesinden E köşesine maliyet 398 ve 399 hücrelik yol bulunur | passed |
| shortestRoute > S.E haritasında nokta hücresi 1 maliyetlidir ve toplam maliyet 2 olur | passed |
| shortestRoute > SE haritasında S hücresinin bedeli ödenmez ve toplam maliyet 1 olur | passed |
| shortestRoute > duvar hücresine girilemez; S#E haritasında shortestRoute null döner | passed |
| shortestRoute > duvarın etrafından dolaşan yol bulunur; S#. ve ..E haritasında maliyet 3 olur | passed |
| shortestRoute > döndürülen yolun ilk hücresi S, son hücresi E, her adım dört yönlü komşuluktur ve yolun maliyeti cost de | passed |
| shortestRoute > eşit maliyetli iki yoldan biri dönebilir; S. ve .E haritasında maliyet 2 ve yol geçerlidir | passed |
| shortestRoute > hücre 1 ile S1E haritasında toplam maliyet 2 olur | passed |
| shortestRoute > hücre 9 ile S9E haritasında 9 rakamının giriş maliyeti 9, E girişi 1 ve toplam maliyet 10 olur | passed |
| shortestRoute > portal ile Sa# ##a ..E haritasında maliyet 3 olur ve yol [0,1] ile [1,2] hücrelerini art arda içerir | passed |
| shortestRoute > yalnız dört yön vardır; S# ve #E haritasında köşegen geçiş yapılmaz ve sonuç null olur | passed |
| shortestRoute > örnek S.9E .#.. .... haritasında en ucuz yolun maliyeti 7 olur | passed |
