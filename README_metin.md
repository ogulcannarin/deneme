# Kelime Sayacı

Bir UTF-8 metin dosyasındaki kelimeleri sayan komut satırı programı.

## Kullanım

En çok geçen 5 kelimeyi listeler (varsayılan):

```
python metin.py metin.txt
```

En çok geçen 2 kelimeyi listeler ve `the` ile `dog` kelimelerini listeden çıkarır:

```
python metin.py metin.txt --en-cok 2 --haric the,dog
```

Program önce satır, kelime ve farklı kelime sayılarını yazar, ardından en çok geçen kelimeleri `kelime adet` biçiminde listeler.

## Dosyalar

- `metin_say.py`: kelimeleri ayırma (`kelimeler`) ve en çok geçen kelimeleri hesaplama (`en_cok`).
- `metin.py`: komut satırı arayüzü.
