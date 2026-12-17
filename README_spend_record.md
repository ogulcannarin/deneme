# Harcama Kayıtları Veri Katmanı

Bu modül yalnızca Python standart kütüphanesini kullanır ve ağ, dosya veya zaman erişimi yapmaz.

## Dosyalar

- `spend_record.py`: `Expense` değer sınıfı. `id`, `day` (YYYY-AA-GG), `category` (yalnız a-z) ve `cents` alanlarını doğrular. Alanları aynı iki kayıt eşittir.
- `spend_repo.py`: `ExpenseRepo` bellek içi deposu. `add`, `remove`, `all`, `to_csv` ve `from_csv` (sınıf yöntemi) sağlar.
- `spend_service.py`: `ExpenseService` servisi. `record`, `month_total`, `by_category` ve `largest` işlemlerini sunar. Depo `repo` özniteliğiyle erişilebilir.

## Kurallar

- Gün doğrulaması yapısaldır: ay 01-12, gün 01-31 aralığında olmalıdır; takvim denetimi yapılmaz.
- `from_csv` yalnızca tam sayı biçimindeki alanları kabul eder; geçersiz satırlarda `ValueError` fırlatır.
- Hatalı girdilerde depoya hiçbir kısmi kayıt eklenmez.
