# Vücut Takip Programı

Kilo kayıtlarınızı tarihleriyle saklar, boyunuza göre vücut kitle indeksinizi (VKİ) hesaplar ve başlangıçtan bu yana kilo değişiminizi gösterir.

## Başlatma

Varsayılan veri dosyası (`weights.json`) geçerli klasörde kullanılır:

```
python bmi_tracker.py
```

Farklı bir veri dosyası vermek için yolunu argüman olarak yazın:

```
python bmi_tracker.py kayitlar.json
```

## Komutlar

- `boy 1.80`: boyunuzu metre cinsinden girin.
- `ekle 2024-01-01 80`: tarihi YYYY-MM-DD biçiminde ve kilonuzu kg cinsinden girin. Ondalık virgül de kabul edilir (`ekle 2024-01-01 78,5`).
- `liste`: kayıtları tarihe göre sıralı gösterir.
- `bmi`: en son kayıtlı kilonuza göre VKİ değerini bir ondalık basamakla gösterir.
- `degisim`: ilk kayda göre kilo değişimini kg cinsinden gösterir (son kilo eksi ilk kilo; negatif değer kilo verdiğinizi gösterir).
- `yardim`: komut listesini gösterir.

Geçersiz bir giriş hata mesajı gösterir ve program çalışmaya devam eder. Kayıtlar ve boy bilgisi veri dosyasında saklanır; program bir sonraki çalışmada bunları yeniden kullanır.

## Örnek Oturum

```
python bmi_tracker.py
boy 1.80
ekle 2024-01-01 80
ekle 2024-02-01 81
bmi
VKİ: 25.0
```
