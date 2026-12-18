# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `filter_expr_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsc0369e72f588).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 48 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCompile > ErrSyntax ve ErrType birbirinden ayrı sentinel hatalardır | passed |
| TestCompile > alan adı _ ile başlayabilir ve rakam içerebilir | passed |
| TestCompile > bilinmeyen karakter ErrSyntax verir | passed |
| TestCompile > boş ve yalnız boşluklardan oluşan ifade ErrSyntax verir | passed |
| TestCompile > boşluklar serbesttir: boşluksuz ifade aynı şekilde derlenir ve eşleşir | passed |
| TestCompile > dengesiz parantez ErrSyntax verir | passed |
| TestCompile > eksik işlenen ErrSyntax verir | passed |
| TestCompile > fazladan belirteç ErrSyntax verir | passed |
| TestCompile > geçerli bir ifade nil olmayan *Filter ve nil hata döndürür | passed |
| TestCompile > kapanmayan metin ErrSyntax verir | passed |
| TestCompile > metin kaçışları (kaçırılmış tırnak ve ters eğik çizgi) doğru çözülür | passed |
| TestCompile > negatif ve kesirli sayı sabiti karşılaştırmada doğru çalışır | passed |
| TestCompile > true ve false ayrılmış sözcüklerdir, alan adı olarak okunmaz | passed |
| TestCompile > zincirleme karşılaştırma a < b < c ErrSyntax verir | passed |
| TestDirectCalls > Compile bilinmeyen karakterde ErrSyntax sentinel hatasını döndürür | passed |
| TestDirectCalls > Compile boş ifadede ErrSyntax sentinel hatasını döndürür | passed |
| TestDirectCalls > Compile dengesiz parantezde ErrSyntax sentinel hatasını döndürür | passed |
| TestDirectCalls > Compile eksik işlenen ifadede (ör. "a ==") ErrSyntax sentinel hatasını döndürür | passed |
| TestDirectCalls > Compile fazladan belirteçte ErrSyntax sentinel hatasını döndürür | passed |
| TestDirectCalls > Compile kapanmayan metinde ErrSyntax sentinel hatasını döndürür | passed |
| TestDirectCalls > Compile zincirleme karşılaştırma a < b < c için ErrSyntax sentinel hatasını döndürür | passed |
| TestDirectCalls > Match derlenmiş ifadeyi kayıt üzerinde değerlendirir ve bool sonucu döndürür | passed |
| TestMatch > ! tüm karşılaştırmayı değillenir: !n == 2 ifadesi !(n == 2) gibidir | passed |
| TestMatch > && sol taraf false iken sağ taraf değerlendirilmez | passed |
| TestMatch > && ve || sağ taraf değerlendirilirse tür hatası verir | passed |
| TestMatch > && önce bağlanır: a || b && c ve a && b || c doğru gruplanır | passed |
| TestMatch > Türkçe örnek ifade örnek kayıtta true döner | passed |
| TestMatch > alan adı tek anahtardır: iç içe harita yolu takip edilmez | passed |
| TestMatch > bool alan tek başına koşul olarak kendi değerini verir | passed |
| TestMatch > bool değerleri sıralama işleciyle karşılaştırmak ErrType verir | passed |
| TestMatch > bool olmayan alan tek başına koşul olarak ErrType verir | passed |
| TestMatch > bool, metin, sayı dışındaki kayıt değeri (nil dahil) kullanılınca ErrType verir | passed |
| TestMatch > eksik alan karşılaştırmayı false yapar, != dahil, ve hata vermez | passed |
| TestMatch > eksik alan sıralama türü hatasından önce gelir: sonuç false, hata yok | passed |
| TestMatch > farklı türler arasında == false, != true olur ve hata vermez | passed |
| TestMatch > int, int64 ve float64 alanları float64 olarak karşılaştırılır | passed |
| TestMatch > kullanılmayan desteklenmeyen kayıt değeri hata üretmez | passed |
| TestMatch > metinler bayt sırasıyla karşılaştırılır | passed |
| TestMatch > negatif ve kesirli sayılar doğru sıralanır | passed |
| TestMatch > parantez gruplamayı değiştirir | passed |
| TestMatch > parantezli ifade bool işlenen olarak karşılaştırılabilir | passed |
| TestMatch > sayı ile metni sıralama işleciyle karşılaştırmak ErrType verir | passed |
| TestMatch > sayı ya da metin sabiti tek başına koşul olarak ErrType verir | passed |
| TestMatch > sayısal sıralama işleçleri sınır değerlerde doğru sonuç verir | passed |
| TestMatch > tek başına eksik alan koşulu false yapar ve hata vermez | passed |
| TestMatch > true ve false sabitleri olduğu gibi değerlendirilir | passed |
| TestMatch > || sol taraf true iken sağ taraf değerlendirilmez | passed |
| TestMatch > çift olumsuzluk bool alanı korur | passed |
