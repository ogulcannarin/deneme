# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts27e4c2a4af60).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCheck > () dengelidir ve (true, -1) doner | passed |
| TestCheck > acik parantezi olmayan kapanis a) icin (false, 1) doner | passed |
| TestCheck > ardisik (a)[b]{c} dengelidir ve (true, -1) doner | passed |
| TestCheck > bos metin dengeli sayilir ve (true, -1) doner | passed |
| TestCheck > eslesmeyen kapanis (] icin (false, 1) doner | passed |
| TestCheck > ic ice ([{}]) dengelidir ve (true, -1) doner | passed |
| TestCheck > ic ice yanlis eslesme ([)] icin ilk hatanin indeksi 2 doner | passed |
| TestCheck > indeksler bayt cinsindendir: 2 bayt olan e harfinden sonraki ( icin indeks 2 doner | passed |
| TestCheck > indeksler bayt cinsindendir: 2 bayt olan e harfinden sonraki ) icin indeks 2 doner | passed |
| TestCheck > kacisli tirnak kapanisi engeller: a" icin kapanmamis tirnagin indeksi 1 doner | passed |
| TestCheck > kapanmamis parantez a( icin (false, 1) doner | passed |
| TestCheck > kapanmamis parantezler arasinda en soldaki indeks doner: a(() | passed |
| TestCheck > kapanmamis parantezler arasinda en soldaki indeks doner: a(b[c | passed |
| TestCheck > kapanmamis tirnak icin tirnagin acilis indeksi doner: a sonrasi tirnak icin indeks 2 | passed |
| TestCheck > kapanmamis tirnak ve acik parantez birlikteyse tirnagin indeksi doner | passed |
| TestCheck > parantez disindaki karakterler yok sayilir: a(b)c dengelidir | passed |
| TestCheck > tirnak icinde kacisli tirnaktan sonraki parantez yok sayilir ve metin dengeli sayilir | passed |
| TestCheck > tirnak icindeki (] yok sayilir ve metin dengeli sayilir | passed |
| TestCheck > tirnak icindeki acik parantez yok sayilir ve metin dengeli sayilir | passed |
| TestCheck > tirnak icindeki kacisli tirnak kapatmaz: """" yapisi dengelidir | passed |
| TestCheck > tirnak icindeki parantezler kapanmis tirnaktan sonra dengeli eslesir | passed |
| TestCheck > tirnak kapandiktan sonraki kapanis icin ilk hatanin indeksi 4 doner | passed |
| TestCheck > tirnak kapandiktan sonraki kapanmamis ( icin indeks 3 doner | passed |
| TestCheck > yanlis turde kapanis [) icin (false, 1) doner | passed |
