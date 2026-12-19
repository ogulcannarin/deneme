# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `vfs_path_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsdc00a27cc374).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 56 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestClean > Clean başı slash olmayan ve boş yolu ErrPath ile reddeder | passed |
| TestClean > Clean dönen hatayı ErrPath sentinel değişkeninin kendisi olarak verir | passed |
| TestClean > Clean kökü slash olarak verir ve köke çözülen yolları da kök yapar | passed |
| TestClean > Clean kökün üstüne çıkan çift nokta için ErrPath döner | passed |
| TestClean > Clean nokta segmentlerini yok sayar | passed |
| TestClean > Clean yinelenen slashları teke indirir ve sondaki slashı atar | passed |
| TestClean > Clean çift nokta segmentini bir üst dizine çıkarır | passed |
| TestSplitPath > SplitPath başı slash olmayan yol için ErrPath döner | passed |
| TestSplitPath > SplitPath kök ve köke çözülen yollar için ErrPath döner | passed |
| TestSplitPath > SplitPath yinelenen ve sondaki slashları temizleyip üst dizin ile adı ayırır | passed |
| TestSplitPath > SplitPath üst düzey bir adın üst dizinini kök yapar | passed |
| TestTree > Delete boş dizini recursive olmadan siler | passed |
| TestTree > Delete dolu dizini recursive ile tüm içeriğiyle siler | passed |
| TestTree > Delete dolu dizini recursive olmadan silmez ve ErrNotEmpty döner | passed |
| TestTree > Delete dosyayı siler | passed |
| TestTree > Delete eksik yol için ErrNotExist döner | passed |
| TestTree > Delete kökü silmez ve ErrPath döner | passed |
| TestTree > Kök ReadFile ile okunamaz ve ErrIsDir döner | passed |
| TestTree > List adları alfabetik verir ve dizin adlarının sonuna slash ekler | passed |
| TestTree > List dosya için ErrNotDir döner | passed |
| TestTree > List eksik yol için ErrNotExist döner | passed |
| TestTree > List yol argümanını temizler | passed |
| TestTree > Mkdir dizin zaten varsa hata vermez | passed |
| TestTree > Mkdir eksik üst dizinleri de oluşturur | passed |
| TestTree > Mkdir sonunda dosya olan yol için ErrNotDir döner | passed |
| TestTree > Mkdir yol argümanını temizler | passed |
| TestTree > Mkdir yolun ortasında dosya varsa ErrNotDir döner | passed |
| TestTree > Move dizini kendi içine taşımaya çalışınca ErrPath döner | passed |
| TestTree > Move dizini kendisine taşımaya çalışınca ErrExist döner | passed |
| TestTree > Move dizini tüm içeriğiyle taşır | passed |
| TestTree > Move dosyayı kendisine taşımaya çalışınca ErrExist döner | passed |
| TestTree > Move dosyayı yeni yola taşır ve eskisini kaldırır | passed |
| TestTree > Move hedef varsa ErrExist döner | passed |
| TestTree > Move hedefin üst dizini yoksa ErrNotExist döner | passed |
| TestTree > Move iki yol argümanını da temizler | passed |
| TestTree > Move kaynak eksik ve hedef var ise ErrNotExist döner | passed |
| TestTree > Move kaynak yoksa ErrNotExist döner | passed |
| TestTree > Move kendi içine taşımada hedefin üst dizini eksikse yine ErrPath döner | passed |
| TestTree > Move yol üzerinde dosya varsa ErrNotDir döner | passed |
| TestTree > NewTree boş bir kök dizin ile başlar | passed |
| TestTree > ReadFile dizin için ErrIsDir döner | passed |
| TestTree > ReadFile eksik yol için ErrNotExist döner | passed |
| TestTree > ReadFile içeriğin kopyasını döner | passed |
| TestTree > Size boş dizin için sıfır döner | passed |
| TestTree > Size boş dosya için sıfır döner | passed |
| TestTree > Size dizin için altındaki tüm dosyaların toplamını döner | passed |
| TestTree > Size dosyanın bayt sayısını döner | passed |
| TestTree > Size eksik yol için ErrNotExist döner | passed |
| TestTree > WriteFile hedef dizinse ErrIsDir döner | passed |
| TestTree > WriteFile kökü hedef alırsa ErrIsDir döner | passed |
| TestTree > WriteFile mevcut dosyanın içeriğini değiştirir | passed |
| TestTree > WriteFile veriyi kopyalar, sonradan değişikliği dosyayı etkilemez | passed |
| TestTree > WriteFile yeni dosya oluşturur ve ReadFile ile okunur | passed |
| TestTree > WriteFile yol argümanını temizler | passed |
| TestTree > WriteFile yol üzerinde dosya varsa ErrNotDir döner | passed |
| TestTree > WriteFile üst dizin yoksa ErrNotExist döner | passed |
