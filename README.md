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

# Rota Planlayıcı (Route Planner)

Şehirler arası yolları tutan ve en kısa rotayı bulan, yalnızca Python standart kütüphanesini kullanan bir kütüphanedir.

## Kullanım

```python
from route_planner import RoutePlanner

planner = RoutePlanner()
planner.add_road('A', 'B', 1)
planner.add_road('B', 'C', 1)
planner.add_road('A', 'C', 5)

planner.shortest_route('A', 'C')   # (['A', 'B', 'C'], 2)
planner.reachable_within('A', 1)   # ['B']

planner.close_road('A', 'B')
planner.shortest_route('A', 'C')   # (['A', 'C'], 5)
```

## Metotlar

- `add_road(city_a, city_b, distance)`: İki şehir arasına çift yönlü yol ekler. Mesafe, sonlu ve 0'dan büyük bir sayı olmalıdır; aksi halde `ValueError` fırlatılır. Bool değerler kabul edilmez. Aynı yol tekrar eklenirse mesafesi güncellenir.
- `close_road(city_a, city_b)`: Yolu iki yönde de kapatır. Kapalı yol sonraki hesaplarda kullanılmaz.
- `shortest_route(start, end)`: Toplam mesafesi en kısa rotayı `(şehir_listesi, toplam_mesafe)` olarak döner. Rota yoksa `None` döner. Bilinmeyen şehir için `KeyError` fırlatılır.
- `reachable_within(city, max_distance)`: Başlangıç şehrinden en kısa toplam mesafesi `max_distance` değerine eşit veya daha küçük olan şehirleri, ad sırasına göre listeler. Başlangıç şehri listeye dahil edilmez. Bilinmeyen şehir için `KeyError` fırlatılır.

## Tasarım Notları

- Yollar, `şehir -> {komşu: mesafe}` biçiminde bir sözlük yapısında tutulur ve her iki yön de güncellenir.
- En kısa rota hesabı, `heapq` ile Dijkstra algoritması kullanılarak yapılır; kenar ağırlıkları toplam mesafeye göre değerlendirilir.
- Kapatılan yollar bağlantı yapısından silinir; bu nedenle hem rota hem erişilebilirlik hesabı onları görmez.
- Bir şehrin tüm yolları kapatılsa bile şehir bilinen şehirler arasında kalır.
