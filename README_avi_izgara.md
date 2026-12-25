# Kelime Avı Çözücü

Bu kütüphane yalnızca Python standart kütüphanesini kullanır ve üç modülden oluşur.

- `avi_izgara.py`: `Izgara(satirlar)` sınıfı. Satırlar boş olmayan, eşit uzunluklu metinler olmalıdır; aksi halde `ValueError` fırlatılır. `satir_sayisi`, `sutun_sayisi` öznitelikleri ve 0 tabanlı `harf(satir, sutun)` metodu bulunur. Izgara dışındaki konumlar `IndexError` üretir.
- `avi_ara.py`: `bul(izgara, kelime)` fonksiyonu kelimenin geçtiği `(satir, sutun, yon)` demetlerini döndürür. Yönler: `D`, `B`, `G`, `K`, `GD`, `GB`, `KD`, `KB`. Sonuçlar satır, sütun, yön sırasına göre sıralıdır. Tek harfli kelimeler yalnızca `D` yönüyle aranır.
- `avi_metin.py`: `coz(izgara, kelimeler)` bulmacanın çözülmüş metnini, `kalan(izgara, kelimeler)` ise kullanılmayan harflerin birleşimini döndürür. Boş kelime her iki fonksiyonda da `ValueError` üretir.

Harfler büyük-küçük harf duyarlı olarak tam olarak karşılaştırılır.
