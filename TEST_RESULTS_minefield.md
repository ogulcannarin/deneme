# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `minefield.test.ts`, the acceptance suite the task owner approved before any code was written (ts4b7190cc5abb).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 31 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| konum > Sağ alt köşe, yani [genişlik-1, yükseklik-1], geçerli bir konumdur ve açılabilir | passed |
| konum > Tahta dışındaki konum open, toggleFlag ve openAround için RangeError fırlatır | passed |
| konum > [0,0] sol üst köşedir; view ilk eleman en üst satır, her satırın ilk karakteri en soldaki hücredir | passed |
| kurulum > Aynı konumun iki kez mayın olarak verilmesi RangeError fırlatır | passed |
| kurulum > Bütün hücrelerin mayın olduğu tahta RangeError fırlatır; tek mayınsız hücre kalan tahta kabul edilir | passed |
| kurulum > Genişlik ya da yükseklik tam sayı değilse ya da birden küçükse RangeError fırlatılır | passed |
| kurulum > Mayınlar tam verilen konumlardır: minesLeft mayın sayısına eşittir ve tahta başta tamamen kapalıdır | passed |
| kurulum > Tahta 1x1 ve mayınsız olabilir; yeni oyun playing ile başlar, bayrak yoktur ve view tek satır # verir | passed |
| kurulum > Tahta dışında bir mayın verilirse RangeError fırlatılır | passed |
| open > Bayraklı hücreyi açmak hiçbir şeyi değiştirmez | passed |
| open > Mayını açmak oyunu kaybettirir; open lost döner ve status lost olur | passed |
| open > Oyun ancak son mayınsız hücre açılınca won olur; öncesinde playing döner | passed |
| open > Yanında mayın olan güvenli hücre yalnızca kendi sayısını gösterir; başka hücre açılmaz | passed |
| open > Yanında mayını olmayan hücre 8 komşusunu açar ve bu, sıfır olan hücrelerden zincirleme yayılır | passed |
| open > Yayılma sırasında bayraklı komşu açılmaz | passed |
| open > Zaten açık hücreyi tekrar açmak hiçbir şeyi değiştirmez | passed |
| openAround > Açık hücrenin yanındaki bayrak sayısı komşu mayın sayısına eşitse bayraksız kapalı komşular açılır | passed |
| openAround > Bayrak sayısı komşu mayın sayısından farklıysa openAround hiçbir şey yapmaz | passed |
| openAround > Yanlış bayrak yüzünden openAround bir mayın açarsa oyun kaybedilir ve diğer komşular yine açılır | passed |
| openAround > Yanında mayın olmayan açık hücrede openAround hiçbir şey yapmaz | passed |
| openAround > openAround kapalı bir hücrede hiçbir şey yapmaz | passed |
| oyun bittikten sonra > Kayıptan sonra açılmamış ve bayraksız her mayın view de * görünür | passed |
| oyun bittikten sonra > Kayıptan sonra bayraklı bir mayın * değil F olarak görünür | passed |
| oyun bittikten sonra > Kayıptan sonra mayın olmayan yanlış bayrak F olarak görünür | passed |
| oyun bittikten sonra > Kayıptan sonra open, toggleFlag ve openAround hiçbir şeyi değiştirmez; durum lost kalır | passed |
| oyun bittikten sonra > Kayıptan sonra toggleFlag bayrağın mevcut durumunu döner ve onu değiştirmez | passed |
| oyun bittikten sonra > Kazanıldıktan sonra open, toggleFlag ve openAround hiçbir şeyi değiştirmez; açılmamış mayın # ola | passed |
| status > status yeni oyunda playing, kazanınca won döner | passed |
| toggleFlag > Açık hücrede toggleFlag hiçbir şey yapmaz ve false döner | passed |
| toggleFlag > Kapalı hücreye bayrak konur ve true döner; ikinci çağrı bayrağı kaldırır ve false döner | passed |
| toggleFlag > minesLeft mayın sayısı eksi bayrak sayısıdır ve negatif olabilir | passed |
