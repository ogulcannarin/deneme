# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsff21e58011a5).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestWrapEmpty > boş metin boş dilim ve nil hata döndürür | passed |
| TestWrapEmpty > yalnız boşluk içeren metin boş dilim döndürür | passed |
| TestWrapGreedy > baştaki ve sondaki boşluklar yok sayılır | passed |
| TestWrapGreedy > birden fazla boşluk tek boşluğa indirilir | passed |
| TestWrapGreedy > boşluk, sekme ve satır sonu kelime ayırıcıdır | passed |
| TestWrapGreedy > satır uzunluğu width'e tam eşitse kabul edilir | passed |
| TestWrapGreedy > satır uzunluğu width'i aşmaz | passed |
| TestWrapGreedy > satıra sığan kelimeler tek boşlukla birleştirilir | passed |
| TestWrapGreedy > sığmayan kelime yeni satıra geçer | passed |
| TestWrapGreedy > tek kelime width'e eşitse bölünmez | passed |
| TestWrapLongWord > bölünen kelimeden sonraki kelime yeni satırda başlar | passed |
| TestWrapLongWord > bölünen kelimenin ilk parçası önceki satıra eklenmez | passed |
| TestWrapLongWord > tam katı uzunluktaki kelime kalan parça olmadan bölünür | passed |
| TestWrapLongWord > width 1 kabul edilir ve her karakter ayrı satır olur | passed |
| TestWrapLongWord > width'ten uzun kelime width uzunluğunda parçalara bölünür | passed |
| TestWrapRunes > rune sayısına göre bölme yapılır | passed |
| TestWrapRunes > uzunluk bayt değil rune sayısıyla ölçülür | passed |
| TestWrapWidthError > negatif width ErrInvalidWidth döndürür | passed |
| TestWrapWidthError > width 0 ErrInvalidWidth döndürür | passed |
| TestWrapWidthError > width kontrolü boş metinden önce yapılır | passed |
