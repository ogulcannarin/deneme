# kredi_plani

Esit taksitli kredi odeme plani hesaplayan Python modulu. Tum hesaplar Decimal ile yapilir ve tutarlar kurusa (0.01) yuvarlanir.

## Kullanim

```python
from kredi_plani import payment_schedule

rows = payment_schedule('1000.00', '0.02', 12)
for row in rows:
    print(row['month'], row['installment'], row['interest'], row['principal'], row['remaining'])
```

## Fonksiyon

`payment_schedule(amount, monthly_rate, months)`

- `amount`: Kredi tutari. Decimal, int, float veya sayi iceren str kabul edilir. Pozitif olmali ve en fazla iki ondalik basamak icermelidir.
- `monthly_rate`: Aylik faiz orani, kesir olarak. `0.02` yuzde 2 anlamina gelir. `-1`'den buyuk olmalidir. Sifir kabul edilir.
- `months`: Pozitif tam sayi.

Donus degeri, her ay icin bir sozluk iceren liste. Sozlukler su anahtarlari icerir:

- `month`: Ay numarasi, 1'den baslar.
- `installment`: O ayki taksit (Decimal).
- `interest`: O ayki faiz (Decimal), kurusa yuvarlanmis.
- `principal`: O ayki anapara odemesi (Decimal), taksit eksi faiz.
- `remaining`: O aydan sonra kalan borc (Decimal).

## Kurallar

- Faiz, o aya kadar kalan borc ile aylik oranin carpimindan hesaplanir ve yarim kurus yukari yuvarlanir.
- Taksit, `P * r / (1 - (1 + r)^-n)` formulu ile hesaplanir ve kurusa yuvarlanir. Faiz orani sifir ise taksit `P / n` olur.
- Son taksit, yuvarlama farkini icerecek sekilde ayarlanir. Boylece son satirdaki `remaining` tam olarak `0` olur. Diger tum taksitler esit kalir.
- Gecersiz girdilerde (sifir veya negatif tutar, kurus hassasiyetini asan tutar, `months` 1'den kucuk veya tam sayi degil, `monthly_rate` -1 veya daha kucuk) `ValueError` firlatilir.
