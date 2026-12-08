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
