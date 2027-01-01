# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `client_record_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tscfedd6d034a8).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 52 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestClientRecord > NewClient ad '|' karakteri içerdiğinde ErrBadClient verir | passed |
| TestClientRecord > NewClient ad satır sonu içerdiğinde ErrBadClient verir | passed |
| TestClientRecord > NewClient boş ya da yalnız boşluklardan oluşan ad için ErrBadClient verir | passed |
| TestClientRecord > NewClient geçerli id, ad ve telefonla Client döndürür; ID, Name ve Phone girdiye eşittir | passed |
| TestClientRecord > NewClient id 0 ve negatif id için ErrBadClient verir | passed |
| TestClientRecord > NewClient id 1'i ve boşluk içeren adı kabul eder | passed |
| TestClientRecord > NewClient telefon rakam olmayan karakter ya da birden fazla '+' içerdiğinde ErrBadClient verir | passed |
| TestClientRecord > NewClient telefonda 6 ya da 16 rakam olduğunda ErrBadClient verir | passed |
| TestClientRecord > NewClient telefonda 7 ve 15 rakamı, '+' isteğe bağlı olarak kabul eder | passed |
| TestClientRepo > Add aynı ID ile ikinci kez çağrılırsa ErrDuplicateClient verir ve ilk kayıt korunur | passed |
| TestClientRepo > Add sonrası Get aynı Client'ı döndürür | passed |
| TestClientRepo > All kayıtları ID sırasıyla döndürür | passed |
| TestClientRepo > Dump her kaydı id|ad|telefon satırı yapar, satırları ID sırasıyla yeni satır karakteriyle birleştirir v | passed |
| TestClientRepo > Get olmayan ID için ErrClientNotFound verir | passed |
| TestClientRepo > LoadClients Dump çıktısını geri okur; yeniden Dump aynı metni verir | passed |
| TestClientRepo > LoadClients boş metinden boş depo üretir | passed |
| TestClientRepo > LoadClients geçersiz kayıt içeriyorsa ErrBadDump verir | passed |
| TestClientRepo > LoadClients id tam sayı değilse ErrBadDump verir | passed |
| TestClientRepo > LoadClients satırı 3 alan değilse ErrBadDump verir | passed |
| TestClientRepo > LoadClients tekrar eden ID içeriyorsa ErrBadDump verir | passed |
| TestClientRepo > NewClientRepo boş depo verir: All boş, Dump boş metin | passed |
| TestClientRepo > Remove kaydı siler; sonrasında Get ErrClientNotFound verir | passed |
| TestClientRepo > Remove olmayan ID için ErrClientNotFound verir | passed |
| TestClientRepo > Update olmayan ID için ErrClientNotFound verir ve depoya kayıt eklemez | passed |
| TestClientRepo > Update var olan kaydı aynı ID ile yeni değerlerle değiştirir | passed |
| TestClientSearchPhoneAndRemove > Remove aynı müşteriyi ikinci kez silmeye çalışınca ErrClientNotFound verir | passed |
| TestClientSearchPhoneAndRemove > Remove ile silinen müşteri için Get ErrClientNotFound verir | passed |
| TestClientSearchPhoneAndRemove > Remove olmayan ID için ErrClientNotFound verir ve depoyu değiştirmez | passed |
| TestClientSearchPhoneAndRemove > Remove sonrası Search silinen müşteriyi döndürmez | passed |
| TestClientSearchPhoneAndRemove > Remove verilen ID'li müşteriyi depodan siler ve nil hata döndürür | passed |
| TestClientSearchPhoneAndRemove > Search '+' ile başlayan telefon önekini kayıtlı telefonun başıyla eşleştirir | passed |
| TestClientSearchPhoneAndRemove > Search adı ve telefonu aynı önekle eşleşen müşteriyi yalnızca bir kez döndürür | passed |
| TestClientSearchPhoneAndRemove > Search telefon önekinin başında olmayan eşleşmeyi saymaz | passed |
| TestClientSearchPhoneAndRemove > Search telefon önekiyle eşleşen müşteriyi döndürür | passed |
| TestClientSearchPhoneAndRemove > Search telefonla eşleşenleri de ada göre, eşitlikte ID'ye göre sıralar | passed |
| TestClientService > Export deponun Dump çıktısını döndürür | passed |
| TestClientService > Import geçersiz metinle ErrBadDump verir ve depo değişmez | passed |
| TestClientService > Import metindeki kayıtlarla depoyu değiştirir; eski kayıtlar kalmaz | passed |
| TestClientService > Import sonrası Export aynı metni verir | passed |
| TestClientService > NewClientService verilen depoyu kullanır; Register kaydı o depoya ekler | passed |
| TestClientService > Register ardışık kayıtlarda ID'yi bir artırır | passed |
| TestClientService > Register boş depoda ID 1 verir | passed |
| TestClientService > Register geçersiz ad ya da telefonla ErrBadClient verir | passed |
| TestClientService > Register kayıtlı bir telefonla ErrPhoneTaken verir | passed |
| TestClientService > Register yeni ID'yi en büyük mevcut ID artı 1 yapar | passed |
| TestClientService > Rename adı değiştirir, ID ve telefonu korur ve güncel Client'ı döndürür | passed |
| TestClientService > Rename geçersiz ad için ErrBadClient verir | passed |
| TestClientService > Rename olmayan ID için ErrClientNotFound verir | passed |
| TestClientService > Search eşleşenleri ada göre sıralar, eşit adlarda ID'ye göre sıralar | passed |
| TestClientService > Search eşleşme yoksa boş liste döndürür | passed |
| TestClientService > Search ön eki adın başıyla büyük ya da küçük harf farkı olmadan eşleştirir | passed |
| TestClientService > Search önek adın başında değilse eşleşme saymaz | passed |
