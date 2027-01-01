# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `card_digits_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts646a947bff9d).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 35 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCheckDigit > Boş metin ErrBadDigits döner | passed |
| TestCheckDigit > Boşluklu girişte eksik rakam hesaplanır: '4539 1488 0343 646' için 7 döner | passed |
| TestCheckDigit > Eksik son rakam hesaplanır: '7992739871' için 3 döner | passed |
| TestCheckDigit > Harf içeren giriş ErrBadDigits döner: '12a' | passed |
| TestCheckDigit > Hesaplanan rakam eklendiğinde Valid true döner: '4539 1488 0343 646' ile 7 | passed |
| TestCheckDigit > Nokta içeren giriş ErrBadDigits döner: '1.2' | passed |
| TestCheckDigit > Sonuna eklenen rakam numarayı geçerli yapar: '12' için 5 döner | passed |
| TestCheckDigit > Sıfırlardan oluşan girişte 0 döner: '00' için 0 döner | passed |
| TestCheckDigit > Tab, CR ve LF yok sayılır: '12 ' için 5 döner | passed |
| TestCheckDigit > Tireli girişte eksik rakam hesaplanır: '4539-1488-0343-646' için 7 döner | passed |
| TestCheckDigit > Yalnız boşluklardan oluşan metin ErrBadDigits döner | passed |
| TestCheckDigit > Yalnız tirelerden oluşan metin ErrBadDigits döner: '--' | passed |
| TestValid > Boş metin false döner | passed |
| TestValid > Boşluklar yok sayılır: '7992 7398 713' geçerli sayılır | passed |
| TestValid > Boşluklar çıkarıldıktan sonra kalan 1 karakter false döner: '5 ' | passed |
| TestValid > Geçerli Luhn numarası true döner: 79927398713 | passed |
| TestValid > Harf içeren giriş false döner: 4539a1488 | passed |
| TestValid > Nokta içeren giriş false döner: 79.92 | passed |
| TestValid > Son rakamı değiştirilen numara false döner: 79927398710 | passed |
| TestValid > Tab, CR ve LF hâlâ yok sayılır: '7992 7398 713' true döner | passed |
| TestValid > Tam 2 karakterli geçerli sayı true döner: 00 | passed |
| TestValid > Tire çıkarıldıktan sonra 1 karakter kalırsa false döner: '5-' | passed |
| TestValid > Tire çıkarıldıktan sonra 2 karakter kalırsa Luhn uygulanır: '1-8' true döner | passed |
| TestValid > Tireler yok sayılır: '7992-7398-713' true döner | passed |
| TestValid > Tireli geçerli numara true döner: 4539-3195-0343-6467 | passed |
| TestValid > Tireli girişte harf false döner: '4539-a' | passed |
| TestValid > Tireli numaranın son rakamı değişince false döner: 4539-3195-0343-6468 | passed |
| TestValid > Toplam 10'un katı değilse false döner: 12 | passed |
| TestValid > Uzun geçerli numara true döner: 4539 1488 0343 6467 | passed |
| TestValid > Uzun numaranın son rakamı değişince false döner: 4539 1488 0343 6468 | passed |
| TestValid > Yalnız boşluklardan oluşan metin false döner | passed |
| TestValid > Çift basamak 1 iki katına çıkınca 2 olur, çıkarma yapılmaz: 18 true | passed |
| TestValid > Çift basamak 4 iki katına çıkınca 8 olur, toplam 10'a bölünmezse false: 48 false | passed |
| TestValid > Çift basamak 5 iki katına çıkınca 10 olur, 9 çıkarılıp 1 kalır: 59 true | passed |
| TestValid > Çift basamak 9 iki katına çıkınca 18 olur, 9 çıkarılıp 9 kalır: 91 true | passed |
