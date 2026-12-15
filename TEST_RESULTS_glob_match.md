# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts2791fa42e294).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 29 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| * joker karakteri > * tek başına boş metinle eşleşir (sıfır karakter) | passed |
| * joker karakteri > * tek başına herhangi bir metinle eşleşir | passed |
| * joker karakteri > *c deseni abc metniyle eşleşir | passed |
| * joker karakteri > *c deseni abd metniyle eşleşmez | passed |
| * joker karakteri > a* deseni sıfır karakterle a metnine eşleşir | passed |
| * joker karakteri > a*b*c deseni aXXbYc metniyle eşleşir | passed |
| * joker karakteri > çok sayıda * içeren desen eşleşir | passed |
| ? joker karakteri > ? boş metinle eşleşmez | passed |
| ? joker karakteri > ? iki karakterlik metinle tek başına eşleşmez | passed |
| ? joker karakteri > ? tam bir karakterle eşleşir | passed |
| ? joker karakteri > ?? deseni iki karakterlik metinle eşleşir | passed |
| ? joker karakteri > a?c deseni abc metniyle eşleşir | passed |
| diğer karakterler > [ karakteri bir karakter sınıfı gibi davranmaz | passed |
| diğer karakterler > [ karakteri sıradan bir karakterdir ve kendisiyle eşleşir | passed |
| hatalı desen > tek ters eğik çizgiyle biten desen RangeError fırlatır (metin eşleşmese bile) | passed |
| hatalı desen > yalnızca tek ters eğik çizgiden oluşan desen RangeError fırlatır | passed |
| tam eşleşme > boş desen boş metinle eşleşir | passed |
| tam eşleşme > desen metnin yalnızca bir parçasıysa (sonek fazlalığı) false döner | passed |
| tam eşleşme > desen metnin yalnızca bir parçasıysa (önek fazlalığı) false döner | passed |
| tam eşleşme > harfleri aynı olan desen ve metin eşleşir | passed |
| ters eğik çizgi kaçışı > \* deseni a metniyle eşleşmez | passed |
| ters eğik çizgi kaçışı > \* deseni gerçek yıldız karakteriyle eşleşir | passed |
| ters eğik çizgi kaçışı > \* deseni joker değildir ve ab metniyle eşleşmez | passed |
| ters eğik çizgi kaçışı > \? deseni a metniyle eşleşmez | passed |
| ters eğik çizgi kaçışı > \? deseni gerçek soru işareti karakteriyle eşleşir | passed |
| ters eğik çizgi kaçışı > \\ deseni tek ters eğik çizgi içeren metinle eşleşir | passed |
| ters eğik çizgi kaçışı > \a deseni sıradan a karakteriyle eşleşir | passed |
| uzun girdiler > 2000 karakterlik desen ve metin üstel süre almadan false döner | passed |
| uzun girdiler > 2000 karakterlik yıldızlı desen uzun metinle üstel süre almadan true döner | passed |
