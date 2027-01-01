# Kostüm Kiralama Programı

Tiyatro kostümlerini bedenine, günlük ücretine ve depozitosuna göre kaydeden, müşteri kiralamalarını tarih aralığıyla ayıran, tamir ve teslim durumlarını takip eden komut satırı programı. Kayıtlar SQLite dosyasında tutulur; varsayılan dosya çalışma klasöründeki `kostum.db` dosyasıdır.

## Başlatma

```
python rental.py <komut> [argümanlar]
```

Veritabanı dosyasını başka bir yol seçmek için `--db` seçeneğini komuttan önce verin:

```
python rental.py --db /tmp/kostum_test.db list-costumes
```

## Örnek komutlar

```
python rental.py add-costume 38 150 500
python rental.py add-customer Ayşe Demir
python rental.py reserve 1 1 2026-06-01 2026-06-03
python rental.py due 2026-06-03
python rental.py hand-over 1
python rental.py return 1 2026-06-05 --repair 120
python rental.py repair-start 1
python rental.py repair-end 1
python rental.py list-costumes
```

## Dosyalar

- `rental_rules.py`: tarih çakışması, geç gün sayısı ve iade hesabı.
- `costume_store.py`: SQLite kalıcılık katmanı (`Store`).
- `rental.py`: argparse ile komut satırı arayüzü.
