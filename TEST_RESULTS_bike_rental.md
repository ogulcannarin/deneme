# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `bike_rental.test.ts`, the acceptance suite the task owner approved before any code was written (ts3c0aed0db83f).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 39 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| bakiye > balance bisiklet elindeyken henüz bırakılmadıysa 0 dır | passed |
| bakiye > balance hiç sürmemiş kullanıcı için 0 dır | passed |
| iade > 20 dakikalık sürüşte giveBack 0 döner | passed |
| iade > dolu istasyon hatasından sonra kullanıcı bisikletini hâlâ taşır | passed |
| iade > elinde bisiklet olmayan kullanıcının giveBack çağrısı RentalError fırlatır | passed |
| iade > giveBack bisikleti istasyona ekler ve bikesAt alfabetik sırada gösterir | passed |
| iade > giveBack dolu istasyonda (bisiklet sayısı kapasiteye eşit) RentalError fırlatır | passed |
| iade > giveBack döndürdüğü ücret balance a eklenir | passed |
| iade > giveBack kiralama dakikasından önceki bir dakikada RentalError fırlatır | passed |
| iade > giveBack kiralama dakikasıyla aynı dakikada yapılırsa kabul edilir ve 0 döner | passed |
| iade > giveBack tanınmayan istasyonda RentalError fırlatır | passed |
| kiralama > bikesAt bisiklet kimliklerini alfabetik sırayla döner | passed |
| kiralama > bikesAt tanınmayan istasyonda RentalError fırlatır | passed |
| kiralama > elinde bisiklet olan kullanıcı rent çağırırsa RentalError fırlatır | passed |
| kiralama > rent bisikleti istasyondan çıkarır: bikesAt kalan bisikletleri verir | passed |
| kiralama > rent boş istasyonda RentalError fırlatır | passed |
| kiralama > rent en küçük alfabetik kimlikli bisikleti verir ve bu kimliği döner | passed |
| kiralama > rent hata verdiğinde istasyondaki bisikletler değişmez | passed |
| kiralama > rent tanınmayan istasyonda RentalError fırlatır | passed |
| kurulum > aynı bisiklet kimliği bir istasyonda iki kez geçiyorsa RentalError fırlatır | passed |
| kurulum > aynı bisiklet kimliği farklı istasyonlarda geçiyorsa RentalError fırlatır | passed |
| kurulum > bisiklet sayısı kapasiteye tam eşitse kurulum kabul edilir | passed |
| kurulum > kurulumda bir istasyonda kapasiteden fazla bisiklet varsa RentalError fırlatır | passed |
| zincir > zincir: 20 dakikada bırakıp 25 te kiralayan kullanıcı 45 te bırakınca 750 alır | passed |
| zincir > zincir: aradaki bekleme süresi T ye eklenmez, 10 ve 35 dakikalık sürüşler toplamı 45 tir ve ücret 750 dir | passed |
| zincir > zincir: son bırakıştan 11 dakika sonraki kiralama yeni zincir başlatır ve ücret 750 olur | passed |
| zincir > zincir: son bırakıştan tam 10 dakika sonra kiralama aynı zincire girer ve ücret 1500 olur | passed |
| zincir > zincir: toplam T 120 yi geçtiğinde 2500 ceza bir kez eklenir ve ikinci ödeme 4000 olur | passed |
| zincir > zincir: önceki ödemeler çıkarılır, ikinci sürüşte 1500 döner ve balance 2250 olur | passed |
| ücret > T=120 dakikalık sürüşte ücret 4500 dür ceza eklenmez | passed |
| ücret > T=121 dakikalık sürüşte ücret 7750 dir | passed |
| ücret > T=135 dakikalık sürüşte ücret 7750 dir | passed |
| ücret > T=136 dakikalık sürüşte ücret 8500 dür kısım 6000 ile sınırlanır | passed |
| ücret > T=30 dakikalık sürüşte ücret 0 dır | passed |
| ücret > T=300 dakikalık sürüşte ücret 8500 dür | passed |
| ücret > T=31 dakikalık sürüşte ücret 750 dir | passed |
| ücret > T=45 dakikalık sürüşte ücret 750 dir | passed |
| ücret > T=46 dakikalık sürüşte ücret 1500 dür | passed |
| ücret > T=60 dakikalık sürüşte ücret 1500 dür | passed |
