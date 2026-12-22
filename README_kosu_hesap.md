# Koşu Günlüğü

Koşularınızı komut satırından kaydeden ve özetleyen küçük bir Python 3.10 programıdır. Kayıtlar, programı çalıştırdığınız klasördeki `kosu.json` dosyasında tutulur.

## Kullanım

```
python kosu.py ekle 2026-12-01 5.20 28:30
python kosu.py liste
python kosu.py ozet --ay 2026-12
python kosu.py rekor
```

- `ekle <tarih> <km> <süre>`: Tarih `YYYY-MM-DD` biçiminde gerçek bir gün olmalı. Mesafe en fazla iki ondalıklı, sıfırdan büyük bir sayı olmalı (nokta ya da virgül kabul edilir). Süre `dd:ss` veya `s:dd:ss` biçiminde olmalı.
- `liste`: Koşuları tarihe göre eskiden yeniye listeler.
- `ozet [--ay YYYY-MM]`: Toplam koşu sayısı, mesafe, süre ve ortalama tempoyu gösterir.
- `rekor`: En hızlı koşuyu ve en uzun koşuyu gösterir.

Hatalı girişlerde program bir hata mesajı yazar, hiçbir şey kaydetmez ve 2 koduyla sonlanır.
