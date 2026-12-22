# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `int_calc_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts19e1aa240e7d).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 48 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCalcAnsAndState > ans hata veren satırlardan etkilenmez: 3 sonrası 1 bölü 0 ErrDivZero, bad + ErrSyntax, ans 3 | passed |
| TestCalcAnsAndState > ans son başarılı Eval sonucunu verir: 3 sonrası 4 + ans eşittir 7 | passed |
| TestCalcAnsAndState > hata veren atama değişkeni atamaz: x = 4 sonrası x = 1 bölü 0 ErrDivZero ve x hâlâ 4 | passed |
| TestCalcAnsAndState > hatalar errors.Is ile eşleşir: ErrSyntax, ErrDivZero ve ErrUnknown her biri kendi hatasıyla eşleşi | passed |
| TestCalcAnsAndState > her hesap makinesi kendi değişkenlerini ve ans değerini tutar: c1'de x atanınca c2'de x ErrUnknown | passed |
| TestCalcAnsAndState > ilk başarılı satırdan önce hata veren satır ans'ı ayarlamaz: z ErrUnknown ve sonra ans ErrUnknown | passed |
| TestCalcAnsAndState > verilen örnekler çalışır: x = 4 eşittir 4, y = x * 2 + 1 eşittir 9, ans + 1 eşittir 10, 10 - 4 - 3 | passed |
| TestCalcAssignment > ad alt çizgiyle başlayamaz: _x = 1 ErrSyntax verir | passed |
| TestCalcAssignment > ad harfle başlar ve harf, rakam ve alt çizgi içerebilir: a_1 = 2 ve a_1 * 3 eşittir 6, B9 = 1 | passed |
| TestCalcAssignment > ad içinde harfler arasına boşluk girilemez ve iki operand boşlukla yan yana ErrSyntax verir: a b =  | passed |
| TestCalcAssignment > ad rakamla başlayamaz: 1x = 2 ErrSyntax verir | passed |
| TestCalcAssignment > ans adına atama ErrSyntax verir ve ans değeri değişmez: 1 + 1 sonrası ans = 5 ErrSyntax, ans 2 | passed |
| TestCalcAssignment > atama satırının değeri ans olur: k = 7 sonrasında ans 7 verir | passed |
| TestCalcAssignment > atama sağ tarafında atanmamış ad ErrUnknown verir ve sol taraftaki ad atanmaz: y = z sonrası y ErrU | passed |
| TestCalcAssignment > atanmamış ad ErrUnknown verir: z + 1 | passed |
| TestCalcAssignment > boşluksuz x=4 atamadır ve 4 verir | passed |
| TestCalcAssignment > değişken yeniden atanabilir: x = 4 ve sonra x = x + 1 yapılınca x 5 olur | passed |
| TestCalcAssignment > sayının eşittir solunda kullanımı ErrSyntax verir: 3 = 4 | passed |
| TestCalcAssignment > x = 4 satırı 4 döner ve x değişkenini atar | passed |
| TestCalcAssignment > y = x * 2 + 1 önceki x ile 9 verir | passed |
| TestCalcAssignment > zincirleme atama a = b = 3 ErrSyntax verir | passed |
| TestCalcErrorIdentity > boş satır ve yalnız boşluk Eval ile errors.Is ErrSyntax sağlar: '' ve ' ' | passed |
| TestCalcErrorIdentity > eksik işlenen, parantez, tanınmayan karakter ve yanlış = Eval ile ErrSyntax döndürür: 2 +, 2 * * | passed |
| TestCalcErrorIdentity > sıfıra bölme Eval ile ErrDivZero döndürür: 4 bölü 0 ve 4 yüzde 0 | passed |
| TestCalcErrorIdentity > tanımsız ad ve ans başarılı sonuçtan önce Eval ile ErrUnknown döndürür: z ve ans | passed |
| TestCalcEvaluation > boşluklar yok sayılır: ' 2 + 3 ' ve '2+3' ikisi de 5 verir | passed |
| TestCalcEvaluation > bölme sıfıra doğru kesilir: -7 bölü 2 eşittir -3 ve 7 bölü -2 eşittir -3 | passed |
| TestCalcEvaluation > kalan Go gibidir: -7 % 3 eşittir -1 ve 7 % -3 eşittir 1 | passed |
| TestCalcEvaluation > parantezler önceliği değiştirir: (2 + 3) * 4 eşittir 20 ve 2 * (3 + 4) eşittir 14 | passed |
| TestCalcEvaluation > sıfıra bölme ErrDivZero verir: 5 bölü 0 ve 0 bölü 0 | passed |
| TestCalcEvaluation > sıfıra göre kalan ErrDivZero verir: 5 % 0 | passed |
| TestCalcEvaluation > tek başına onluk tam sayı kendi değerini verir: 42 ve 0 | passed |
| TestCalcEvaluation > tekli eksi biçimleri: -3, -(2+1), 2*-3, --3 ve -(-3) sırasıyla -3, -3, -6, 3, 3 verir | passed |
| TestCalcEvaluation > tekli eksi toplama ve çıkarmadan sıkı bağlanır: 2 - -3 eşittir 5 ve -2 + 5 eşittir 3 | passed |
| TestCalcEvaluation > toplama ve çıkarma soldan sağa işlenir: 10 - 4 - 3 eşittir 3 ve 10 - 4 + 3 eşittir 9 | passed |
| TestCalcEvaluation > yeni hesap makinesinde ans henüz başarılı sonuç olmadığı için ErrUnknown verir | passed |
| TestCalcEvaluation > çarpma bölme ve kalan soldan sağa işlenir: 100 bölü 10 bölü 5 eşittir 2 ve 2 * 7 % 4 eşittir 2 | passed |
| TestCalcEvaluation > çarpma ve bölme toplama ve çıkarmadan önce gelir: 2 + 3 * 4 eşittir 14 ve 2 * 3 - 4 eşittir 2 | passed |
| TestCalcRequiredErrors > atanmamış ad errors.Is ile ErrUnknown'a eşittir: 'z + 1' | passed |
| TestCalcRequiredErrors > boş satır errors.Is ile ErrSyntax'a eşittir: '' | passed |
| TestCalcRequiredErrors > eksik ve yanlış sözdizimi errors.Is ile ErrSyntax'a eşittir: '2 3', '3 = 4', '2 +' | passed |
| TestCalcSyntaxErrors > boş satır ve yalnız boşluklar ErrSyntax verir: '' ve ' ' | passed |
| TestCalcSyntaxErrors > eksik işlenen ErrSyntax verir: 2 +, 2 * * 3, x =, = 3 | passed |
| TestCalcSyntaxErrors > parantez hataları ErrSyntax verir: (2 + 3, 2 + 3), () | passed |
| TestCalcSyntaxErrors > sözdizimi doğruysa soldan sağa ilk çalışma zamanı hatası döner: z + 1 bölü 0 ErrUnknown ve 1 bölü | passed |
| TestCalcSyntaxErrors > sözdizimi hatası çalışma zamanı hatasından önce bulunur: x bölü 0 + ve z + ErrSyntax verir | passed |
| TestCalcSyntaxErrors > tanınmayan karakter ErrSyntax verir: 2 $ 3, 2.5, 2 # 1 | passed |
| TestCalcSyntaxErrors > tekli artı yoktur: +3 ve 2 + +3 ErrSyntax verir | passed |
