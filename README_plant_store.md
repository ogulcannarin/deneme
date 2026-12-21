# Bitki Sulama Takip Programı

Evdeki bitkilerin son sulama zamanını tutar ve sulama zamanı gelenleri listeler.
Her bitki kendi sulama aralığıyla (gün) eklenir.

## Başlatma

```
python plant_tracker.py
python plant_tracker.py --db bahce.db
```

Varsayılan veri dosyası çalışma klasöründeki `plant_tracker.db` dosyasıdır; `--db` ile başka bir dosya seçilebilir.

## Komutlar

- `add NAME DAYS` bitki ekler; DAYS sulama aralığıdır (gün, en az 1).
- `water NAME` bitkiyi şimdi sulandı olarak kaydeder.
- `due` sulama zamanı gelen bitkileri ad sırasıyla listeler.
- `quit` programdan çıkar. Girdi bittiğinde de program sonlanır.

Veriler bir sonraki çalıştırmada da kalır.
