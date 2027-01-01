# Arıcılık Programı

Komut satırından çalışan kovan kayıt programı. Kayıtlar, verdiğiniz JSON dosyasında saklanır ve program kapatılıp açıldığında kayıtlar yerinde kalır.

## Başlatma

```
python apiary.py apiary.json add-hive Kovan 1
python apiary.py apiary.json maintain 1 2026-05-03 ana kraliçe kontrolü
python apiary.py apiary.json harvest 1 12.5 2026-08-01
python apiary.py apiary.json sell Ali Yılmaz 4 80 2026-08-10 unpaid
python apiary.py apiary.json pay Ali Yılmaz 120 2026-09-01
python apiary.py apiary.json idle 30
```

Komutlar: `add-hive`, `hives`, `maintain`, `idle DAYS`, `harvest`, `honey`, `sell ... paid|unpaid`, `debts`, `pay`.
Tarihler YYYY-MM-DD biçimindedir. Hatalı bir işlemde program açıklama mesajı gösterir ve çıkış kodu 2 ile sonlanır.

## Dosya yapısı

- `apiary.py`: komut satırı girişi
- `apiary_store.py`: `Store` sınıfı (bölümleri birleştirir)
- `apiary_store_core.py`: ortak veri, doğrulama ve JSON kaydetme/okuma
- `apiary_store_hives.py`: kovanlar ve bakımlar
- `apiary_store_honey.py`: hasat, bal stoku ve satışlar
- `apiary_store_debts.py`: alıcı borçları ve ödemeler
