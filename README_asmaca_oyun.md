# Adam Asmaca (Terminal)

Terminalde oynanan İngilizce adam asmaca oyunu. Kelimeler yalnız küçük harflerden (a-z) oluşmalıdır.

## Kullanım

Programı kelime ve isteğe bağlı can sayısıyla başlatın (can varsayılan olarak 6'dır):

```
python asmaca.py kedi
python asmaca.py kedi --can 4
```

Her satıra bir harf yazıp Enter'a basın. Program her tahminden sonra `görünüm | can: kalan` satırını gösterir. Geçersiz ya da daha önce denenmiş harfler `hata:` ile bildirilir ve canınızı azaltmaz. Kelimeyi bulursanız `kazandın`, canınız biterse `kaybettin, kelime: ...` yazılır.

## Dosyalar

- `asmaca_oyun.py`: oyun kuralları (`Oyun` sınıfı).
- `asmaca.py`: terminal arayüzü ve komut satırı girişi.
