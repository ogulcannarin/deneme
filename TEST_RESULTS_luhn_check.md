# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts9e4871dcc973).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 19 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestValid > 00 geçerlidir: tüm rakamların toplamı 0, 10'a bölünür | passed |
| TestValid > 11 geçersizdir: toplam 1+2=3, 10'a bölünmez | passed |
| TestValid > 18 geçerlidir: sağdan ikinci rakam 1 iki katına çıkar (2), toplam 10 | passed |
| TestValid > 59 geçerlidir: iki katına çıkan 5 değeri 10 olur, 9 çıkarılıp 1 olur, toplam 9+1=10 | passed |
| TestValid > 79927398710 (son rakamı bozulmuş) geçersizdir ve false döner | passed |
| TestValid > 79927398713 geçerli bir Luhn numarasıdır ve true döner | passed |
| TestValid > 83 geçerlidir: iki katına çıkan 8 değeri 16 olur, 9 çıkarılıp 7 olur, toplam 3+7=10 | passed |
| TestValid > ASCII olmayan rakamlar (Arapça-Hint rakamları) geçerli rakam sayılmaz ve false döner | passed |
| TestValid > baştaki ve sondaki boşluklar yok sayılır: " 18 " true döner | passed |
| TestValid > boş metin false döner | passed |
| TestValid > boşluk sayılmayan tab karakteri rakam olmayan karakter sayılır: "1\t8" false döner | passed |
| TestValid > boşluklar yok sayılır: "7992 7398 713" geçerli olarak true döner | passed |
| TestValid > boşluklardan sonra tek rakam kalan "1 " false döner | passed |
| TestValid > harf içeren "1a8" rakam olmayan karakter nedeniyle false döner | passed |
| TestValid > tek karakterli "0" (en az 2 karakter şartı) false döner | passed |
| TestValid > tek karakterli "1" (en az 2 karakter şartı) false döner | passed |
| TestValid > tire içeren "7992-7398-713" rakam olmayan karakter nedeniyle false döner | passed |
| TestValid > uzun standart geçerli numara "378282246310005" true döner | passed |
| TestValid > yalnız boşluklardan oluşan metin false döner (kalan karakter sayısı 0) | passed |
