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

# Klinik Randevu API

Bir klinik için doktor ve hasta kaydı, haftalık çalışma saatleri, randevu oluşturma ve iptal işlemlerini yöneten FastAPI tabanlı bir backend.

## Mimari

- clinic_service.py: İş kurallarını içeren saf Python servisi (ClinicService) ve SQLite erişim katmanı. Kurallar burada uygulanır; API katmanı yalnızca servisi çağırır.
- clinic_api.py: create_app(db_path, clock=None) ile oluşturulan ince FastAPI katmanı. Alan hatalarını HTTP kodlarına çevirir: bilinmeyen kimlik 404, çakışma 409, geçersiz istek veya kural ihlali 422.
- Veriler SQLite dosyasında saklanır; uygulama yeniden başlatıldığında veriler korunur.

## Kullanım

from clinic_api import create_app

app = create_app('clinic.db')

Swagger arayüzü /docs adresinde, OpenAPI şeması /openapi.json adresinde sunulur.

## Kurallar

- Randevular 30 dakikalıktır ve başlangıç, doktorun bir çalışma aralığının içinde ve o aralığın başlangıcından itibaren 30 dakikalık ızgaraya uymalıdır.
- Bir doktorda veya bir hastada çakışan randevu 409 ile reddedilir.
- Geçmiş bir başlangıç zamanı 422 ile reddedilir. Şu an, enjekte edilebilir bir saatten (clock) alınır; varsayılan yerel sistem saatidir.
- Zaman damgaları yerel saate göre saf (saat dilimi içermeyen) ISO 8601 metinleridir. Saat dilimi ekli başlangıçlar 422 ile reddedilir.
- İptal edilen randevu satırı 'cancelled' durumuyla saklanır, hasta geçmişinde görünür ve ilgili saat yeniden alınabilir hale gelir.
- Boş saatler listesi yalnızca gelecekteki ve henüz alınmamış 30 dakikalık başlangıçları içerir.
- Çalışma saati değiştirildiğinde mevcut randevular yeniden doğrulanmaz.

## Uç noktalar

- POST /doctors, GET /doctors, GET /doctors/{id}
- PUT /doctors/{id}/working-hours/{weekday} (weekday: 0 Pazartesi - 6 Pazar)
- GET /doctors/{id}/free-slots?date=YYYY-MM-DD
- POST /patients, GET /patients, GET /patients/{id}
- GET /patients/{id}/appointments (past ve upcoming anahtarları)
- POST /appointments, POST /appointments/{id}/cancel
