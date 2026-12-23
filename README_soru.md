# Soru Bankası

Sınav hazırlığı için SQLite tabanlı bir soru bankası. Veriler, komutu çalıştırdığınız klasördeki `sorular.db` dosyasında tutulur.

## Kullanım

Komutları `soru.py` dosyasının bulunduğu klasörden, Python ile çalıştırın:

```
python soru.py ekle "Tarih" "Osmanlı kimdir?" "Osman"
python soru.py sor --konu "Tarih"
python soru.py yanitla 1 "osman"
python soru.py istatistik
```

Komutlar:

- `ekle <konu> <soru> <cevap>`: soruyu ekler ve numarasını gösterir.
- `sor [--konu K]`: en az doğru yanıtlanmış soruyu gösterir.
- `yanitla <no> <cevap>`: cevabı kontrol eder ve kaydeder.
- `istatistik`: her konu için soru sayısını, doğru ve yanlış yanıtları gösterir.

Boş konu, soru veya cevap kabul edilmez. Hatalı girdilerde program bir mesaj gösterir ve çıkış kodu 2 ile sonlanır; veriler değişmez.
