# tekrar

Tekrarlanan etkinliklerin tarihlerini hesaplayan, yalnızca standart kütüphaneyi kullanan küçük bir Python kütüphanesidir. Tüm tarihler `datetime.date` nesneleridir.

## Modüller

- `tekrar_kural.py`: `Kural(tur, aralik=1, gunler=(), bitis=None, adet=None)` sınıfı. `tur` değeri `gun`, `hafta` ya da `ay` olabilir. `gunler` yalnızca `hafta` türünde verilebilir; 0 (pazartesi) ile 6 (pazar) arasındaki günler tekrarsız ve sıralı bir demet olarak saklanır. `bitis` ile `adet` birlikte verilemez. Geçersiz değerler `ValueError` fırlatır.
- `tekrar_uret.py`: `tarihler(baslangic, kural, atla=())` eskiden yeniye tarih üreten bir üretecdir; sınırsız kurallarda liste oluşturmaz. `sonraki(baslangic, kural, gun, atla=())` verilen günden sonraki ilk etkinliği ya da yoksa `None` değerini döndürür.
- `tekrar_metin.py`: `anlat(kural)` kuralı Türkçe, tek satırlık bir açıklamaya çevirir.

## Kurallar

- `gun`: başlangıç tarihinden itibaren her `aralik` günde bir.
- `hafta`: haftalar pazartesi başlar; başlangıcın haftası ilk haftadır. Seçilen günler (ya da başlangıcın haftalık günü) `aralik` haftada bir üretilir; başlangıçtan önceki günler dahil edilmez.
- `ay`: başlangıcın ay günü `aralik` ayda bir üretilir; o ayda bu gün yoksa ayın son günü kullanılır.
- `atla` içindeki tarihler çıktıya girmez, ancak `adet` sayımında yer alır.
- `bitis` tarihi dahildir.
