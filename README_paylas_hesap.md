# Paylaşım Programı

Arkadaşlar arasındaki ortak harcamaları komut satırından tutar. Veriler, komutu çalıştırdığınız klasördeki `paylas.json` dosyasında saklanır.

Örnek kullanım:

```
python paylas.py ekle Ali 120 "Ali,Veli,Ayse"
python paylas.py ekle "Ali Can" 12,5 "Ali Can, Veli Ak"
python paylas.py liste
python paylas.py bakiye
python paylas.py odeme
python paylas.py sil 1
```

Komutlar:

- `ekle <ödeyen> <tutar> <kişiler>`: Harcama ekler. Kişiler virgülle ayrılır.
- `liste`: Harcamaları numaralarıyla listeler.
- `bakiye`: Her kişinin bakiyesini gösterir (artı alacak, eksi borç).
- `odeme`: Borçları kapatmak için yapılması gereken ödemeleri gösterir.
- `sil <no>`: Harcamayı numarasıyla siler.

Tutarlar en fazla iki ondalık haneli olabilir; ondalık ayırıcı olarak nokta veya virgül kullanılabilir.
