# Harcama Kayıtları Veri Katmanı

Bu paket, yalnızca Python standart kütüphanesini kullanan bellek içi bir harcama veri katmanıdır.

## Modüller

- `outgo_record.py`: Doğrulamalı `Expense` kaydı (`id`, `day`, `category`, `cents`).
- `outgo_repo.py`: `ExpenseRepo` deposu; ekleme, silme, sıralı listeleme ve CSV dönüşümü (`to_csv`, `from_csv`).
- `outgo_service.py`: `ExpenseService` iş kuralları; kayıt oluşturma, aylık toplam, kategori toplamları ve en büyük harcamalar.

## Kurallar

- Tarih biçimi `YYYY-AA-GG`; ay 01-12, gün 01-31 aralığında olmalıdır. Takvim denetimi yapılmaz.
- Ay biçimi `YYYY-AA`; ay 01-12 dışındaki değerler `ValueError` üretir.
- Kategori yalnızca küçük `a-z` harflerinden oluşan boş olmayan bir metindir.
- `id` ve `cents` 1 veya daha büyük tam sayılardır; `bool` değerleri kabul edilmez.
- CSV biçimi: ilk satır `id,day,category,cents`, ardından her kayıt bir satır; satırlar `\n` ile ayrılır ve sonda satır sonu yoktur.
