\#Githup
ilk branch denemesi
Pull Request öğreniyorum.
İkinci Pull Request çalışmam.
ucuncu pull request çalışmam
deneme 4

## Projenin Amacı

tests
## 


# Shopping Cart Module

`shopping_cart.py` provides a `Cart` class for a simple shopping cart.

## Usage

```python
from shopping_cart import Cart

cart = Cart()
cart.add_item('elma', 2, '1.50')
cart.add_item('elma', 3, '1.50')   # quantities are summed: 5 x 1.50
cart.add_item('ekmek', 1, '2.25')
cart.apply_discount(10)            # discount applies to the whole total
print(cart.total())                # Decimal('9.68')
cart.remove_item('ekmek')
```

## Behaviour

- `add_item(name, quantity, unit_price)`: quantity must be an int of at least 1. Unit price may be a Decimal, int, float, or numeric string, and must be >= 0. Booleans are rejected. Repeated adds of the same name sum quantities. A repeated name with a different unit price raises `ValueError`.
- `remove_item(name)`: removes the whole line. Raises `KeyError` if the product is not in the cart.
- `apply_discount(percent)`: percent must be in [0, 100]. A new discount replaces the previous one. Use `clear_discount()` to remove it.
- `total()`: sum of quantity times unit price, minus the discount applied to the whole subtotal, rounded to 0.01 with ROUND_HALF_UP. An empty cart returns `Decimal('0')`.
- Money is handled with `decimal.Decimal` throughout. Floats are converted through `str()`.


# Akıllı Araç Envanter ve Değerleme API'si

Katmanlı bir FastAPI uygulaması. Araç envanteri, fiyat geçmişi, deterministik değerleme, karşılaştırma ve benzer araç bulma özelliklerini sunar. Veriler SQLite veritabanında kalıcı olarak saklanır.

## Dosyalar

- fleet_registry.py: alan sabitleri, doğrulama kuralları, değerleme ve benzerlik fonksiyonları, SQLite deposu (VehicleRepository) ve iş kurallarını içeren VehicleService.
- fleet_api.py: REST katmanı. create_app(db_path) fabrikası, hata eşlemesi (LookupError -> 404, ValueError -> 422) ve OpenAPI belgeleri.

## Veri alanları

brand, model, year, mileage_km, fuel_type, transmission, body_type, price.

- fuel_type: petrol, diesel, lpg, hybrid, electric
- transmission: manual, automatic
- body_type: sedan, hatchback, suv, coupe, station_wagon, minivan
- year: 1886 ile gelecek takvim yılı arasında
- mileage_km: negatif olmayan tam sayı
- price: pozitif, en fazla 2 ondalık basamaklı sayı; veritabanında metin olarak saklanır, JSON'da 2 haneye yuvarlanmış sayı olarak döner

## Uç noktalar

- POST /vehicles: araç oluşturur (201)
- GET /vehicles: filtreli ve sayfalı listeleme (marka, fuel_type, body_type, transmission, limit, offset)
- GET /vehicles/compare?ids=1&ids=2: 2 ile 5 arasında benzersiz aracı karşılaştırır
- GET /vehicles/{id}: araç detayı
- PUT /vehicles/{id}: kısmi güncelleme
- DELETE /vehicles/{id}: yumuşak silme (204)
- GET /vehicles/{id}/value: tahmini değer (isteğe bağlı current_year sorgu parametresi)
- GET /vehicles/{id}/price-history: fiyat geçmişi (silinmiş araçlar için de)
- GET /vehicles/{id}/similar: benzer araçlar (varsayılan limit 5)
- GET /docs ve GET /openapi.json: Swagger belgeleri

## Veritabanı yapısı

- vehicles: id, brand, model, year, mileage_km, fuel_type, transmission, body_type, price (TEXT), deleted (0 veya 1)
- price_history: id, vehicle_id, price (TEXT), changed_at (UTC ISO-8601)

## Değerleme

Taban değer aracın saklanan fiyatıdır. Yaş çarpanı 1 / (1 + 0,05 x yaş), kilometre çarpanı 1 / (1 + km / 200000) olarak uygulanır. Yakıt ve vites için sabit çarpan tabloları kullanılır. Sonuç negatif olmaz ve 2 haneye yuvarlanır.

## Yerel çalıştırma

1. Python 3.10 veya üzeri bir ortam hazırlayın.
2. Bağımlılıkları kurun: pip install fastapi uvicorn
3. Uygulamayı başlatın: uvicorn fleet_api:create_app --factory --reload
4. Tarayıcıda http://127.0.0.1:8000/docs adresini açın.

Varsayılan veritabanı dosyası çalışma dizininde fleet.db olarak oluşturulur. Farklı bir dosya için create_app('yol/dosya.db') çağrısını kullanın.

## Bilinen sınırlamalar

- Tek bir SQLite bağlantısı kullanılır; yoğun eşzamanlı yazımlar için bağlantı havuzu ve kilit yönetimi eklenmelidir.
- Benzerlik ağırlıkları ve değerleme katsayıları sabittir; ihtiyaca göre yapılandırılabilir hale getirilebilir.
- Kimlik doğrulama ve yetkilendirme bu sürümde yoktur.

# Bank Account System

A small in-memory bank account system split into four modules.

## Modules

- bank_models.py: Account and Transaction data types, kind constants, and the exceptions InsufficientFundsError (a ValueError) and UnknownAccountError (a KeyError).
- bank_ledger.py: Ledger, an append-only record of successful operations with global sequence numbers starting at 1.
- bank_service.py: AccountService, which opens accounts and performs deposit, withdraw and transfer operations.
- bank_statement.py: StatementReport, which builds an account statement with the running Decimal balance after each entry.

## Usage

    from bank_service import AccountService
    from bank_statement import StatementReport
    from decimal import Decimal

    service = AccountService()
    a = service.open_account('Ali')
    b = service.open_account('Ayse')
    service.deposit(a, Decimal('100.50'))
    service.transfer(a, b, Decimal('40'))
    for line in StatementReport.build(service, a):
        print(line.seq, line.kind, line.amount, line.balance_after)

## Rules

- All amounts are Decimal values kept exactly as given; ints are converted to Decimal.
- Amounts must be positive and finite.
- Failed operations change no balance and create no ledger entry.
- A transfer is one ledger entry visible in the statements of both accounts.
- A transfer to the same account is rejected.
- Balances are held in memory and are lost when the process exits.
