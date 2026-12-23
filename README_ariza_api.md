# Ariza API

Küçük bir bina arıza kayıtları REST API'si. FastAPI ile yazılmıştır ve veriler bellekte tutulur.

## Çalıştırma

```
uvicorn ariza_api:app --reload
```

## Modül

- `create_app()`: Her çağrıda boş veriyle yeni bir FastAPI uygulaması döndürür.
- `app`: `create_app()` ile oluşturulmuş modül düzeyindeki uygulama.

## Uç Noktalar

- `POST /tickets`: Kayıt oluşturur (`title` 1-100 karakter, baştaki ve sondaki boşluklar atılır; `priority` varsayılanı `normal`).
- `GET /tickets?status=&priority=`: Kayıtları listeler; önce yüksek öncelik, sonra id'ye göre sıralanır.
- `GET /tickets/{id}`: Kaydı getirir.
- `POST /tickets/{id}/assign`: Kişi atar ve durumu `in_progress` yapar.
- `POST /tickets/{id}/notes`: Nota metin ekler.
- `POST /tickets/{id}/done`: Kaydı tamamlar.
- `POST /tickets/{id}/reopen`: Tamamlanmış kaydı yeniden açar ve atamayı kaldırır.

## Durum Kuralları

- Geçersiz gövde veya sorgu değeri 422 döner ve hiçbir veri değişmez.
- Olmayan kayıt 404 döner.
- Geçersiz durum geçişleri 409 döner.
