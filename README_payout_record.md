# Harcama Kayıtları Veri Katmanı

Yalnız standart kütüphane kullanan üç modülden oluşur.

- `payout_record.py`: `Expense` kaydı. `id`, `day` (YYYY-AA-GG), `category` (yalnız küçük a-z harfleri) ve `cents` alanlarını doğrular; dört alan birlikte eşitlik karşılaştırması yapılır.
- `payout_repo.py`: `ExpenseRepo` bellek içi deposu. `add`, `remove`, `all` ve `to_csv` yöntemleri ile `from_csv` sınıf yöntemi bulunur. CSV biçimi `id,day,category,cents` başlığını kullanır; satırlar `\n` ile ayrılır ve sonda satır sonu yoktur.
- `payout_service.py`: `ExpenseService` kayıt ekleme, aylık toplam, kategori toplamları ve en büyük harcamalar işlemlerini sağlar. Ay biçimi YYYY-AA olmalı ve ay numarası 01-12 aralığında olmalıdır.

Ay ve gün kontrolleri yalnız biçim ve aralık denetimi yapar; takvim doğrulaması yapılmaz.