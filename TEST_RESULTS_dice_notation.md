# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `dice_notation_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tscb4a8dc07acd).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 55 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestChance > Chance 10d10kh3 için 30 değerinde 0,0701908264 verir (1e-9 sapma kabul), 0 ve 31 sınırları da doğru | passed |
| TestChance > Chance 2d6 için en küçük ve en büyük toplam sınırlarında doğru olasılık verir: 2 için 1, 12 için 1 bölü 36, | passed |
| TestChance > Chance 2d6+3 için atLeast 10 değerinde 21 bölü 36 verir | passed |
| TestChance > Chance 2d6+3 için sınır değerlerde doğru olasılık verir: 5 için 1, 15 için 1 bölü 36, 16 için 0 | passed |
| TestChance > Chance 3d6+2d8-1 için -100 değerinde 1, 1000 değerinde 0 verir ve sonuç hep 0 ile 1 arasındadır | passed |
| TestChance > Chance d6 için 1 ve 6 sınırlarında doğru olasılık verir: 1 için 1, 6 için 1 bölü 6, 7 için 0 | passed |
| TestChance > Chance negatif zar terimini hesaba katar: -d6 için -6 ise 1, -1 ise 1 bölü 6, 0 ise 0 | passed |
| TestChance > Chance sabit 5 için atLeast 5 ise 1, 6 ise 0 verir | passed |
| TestChance > Chance tutulan zarları hesaba katar: 2d6kh1 için 6 ise 11 bölü 36; 2d6kl1 için 2 ise 25 bölü 36 ve 6 ise 1  | passed |
| TestChance > Chance çıkarılan terimleri birleştirir: d6-d6 için atLeast 0 olasılığı 7 bölü 12 | passed |
| TestMinMax > Boşluklu ' D% - 2d6kh1 ' ifadesi için Min -5 ve Max 99 verir | passed |
| TestMinMax > Eksi terim için Min ve Max uçları ters çevrilir: 2d6-1d4 için -2 ve 11 | passed |
| TestMinMax > Min ve Max -d20 için -20 ve -1 verir | passed |
| TestMinMax > Min ve Max 2d6+3 için 5 ve 15 verir | passed |
| TestMinMax > Sayı terimi için Min ve Max değerin kendisidir: 5 ve -5 | passed |
| TestMinMax > Tutulan zarlar Min ve Max'ta hesaba katılır: 3d6kh2 için 2 ve 12, 2d6kl1 için 1 ve 6 | passed |
| TestParseHata > Boş ve yalnız boşluktan oluşan ifade ErrSyntax verir | passed |
| TestParseHata > Sayı terimine tutma eklenemez ve ErrSyntax verir | passed |
| TestParseHata > Tutma harfleri yalnız küçük harfle yazılır; KH ve Kl ErrSyntax verir | passed |
| TestParseHata > Tutulan sayı 0 ise ErrSyntax verir | passed |
| TestParseHata > Tutulan sayı zar adedinden büyükse ErrSyntax verir | passed |
| TestParseHata > Yazım hataları ErrSyntax verir | passed |
| TestParseHata > Yüz sayısı 0 ErrSyntax verir | passed |
| TestParseHata > Zar adedi 0 ErrSyntax verir | passed |
| TestParseKabul > 3d6 zar terimi geçerli bir ifadedir | passed |
| TestParseKabul > 5 sayı terimi geçerli bir ifadedir | passed |
| TestParseKabul > Büyük D harfi 3D6 için kabul edilir | passed |
| TestParseKabul > Eksi ile terim arasında boşluk kabul edilir; baştaki ve sondaki boşluklar yok sayılır | passed |
| TestParseKabul > Terim içinde boşluk ErrSyntax verir | passed |
| TestParseKabul > Terimler arasında boşluk serbesttir | passed |
| TestParseKabul > Tutulan sayı zar adediyle eşit olabilir: 2d6kh2 ve 3d6kl3 geçerlidir | passed |
| TestParseKabul > Zar adedi yazılmazsa 1 alınır: d20 geçerlidir ve String 1d20 verir | passed |
| TestParseKabul > d% ve d100 geçerlidir ve ikisi de 100 yüzlüdür | passed |
| TestParseKabul > kh ve kl ile tutma ifadeleri geçerlidir | passed |
| TestParseKabul > İlk terimde + işareti ErrSyntax verir | passed |
| TestParseKabul > İlk terimin önündeki tek eksi kabul edilir | passed |
| TestParseSinir > Herhangi bir terimdeki sınır ihlali ErrLimit verir | passed |
| TestParseSinir > Sayı terimi 10000 kabul edilir, 10001 ErrLimit verir | passed |
| TestParseSinir > Sözdizimi hatası sınır hatasından önce gelir | passed |
| TestParseSinir > Yüz sayısı 100 kabul edilir, 101 ErrLimit verir | passed |
| TestParseSinir > Zar adedi 20 kabul edilir, 21 ErrLimit verir | passed |
| TestRoll > Roll d% için roll(100) çağırır | passed |
| TestRoll > Roll her zar için soldan sağa bir kez roll(yüz) çağırır ve yüzleri sırayla verir | passed |
| TestRoll > Roll kl ile tutulan en düşük zarları toplar | passed |
| TestRoll > Roll negatif zar terimini toplamdan çıkarır | passed |
| TestRoll > Roll sayı terimini zar atmadan toplama ekler | passed |
| TestRoll > Roll tutulmayan zarları da faces içinde sırayla verir ve toplama yalnız tutulanları katar | passed |
| TestRoll > Roll zar içermeyen ifadede hiç zar atmaz ve faces boş olur | passed |
| TestString > String baştaki eksiyi korur: -d20 için -1d20, - 2d6 için -2d6 | passed |
| TestString > String baştaki ve sondaki boşlukları atıp D% ifadesini 1d100-2d6kh1 yazar | passed |
| TestString > String büyük D'yi küçük d yazar ve adedi her zaman yazar: 3D6 için 3d6, d20 için 1d20 | passed |
| TestString > String d% için yüzü 100 yazar: d%+d% için 1d100+1d100 | passed |
| TestString > String sayı terimini rakamlarıyla yazar: 5 için 5, -5 için -5 | passed |
| TestString > String terimleri boşluksuz ve sırayla yazar: 2d6 + 5 - 3 için 2d6+5-3 | passed |
| TestString > String tutma harflerini küçük yazar: 4D6kl1 + 2d8kh2 için 4d6kl1+2d8kh2 | passed |
