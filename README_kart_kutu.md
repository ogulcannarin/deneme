# kart.py

Yabancı dil kelimelerini kutu yöntemiyle çalışmak için komut satırı programı.

Kelimeler çalışılan klasördeki `kartlar.json` dosyasında tutulur. Her kelime 1 ile 5 arasında bir kutuda başlar. Doğru cevapta kutu bir artar (en fazla 5), yanlış cevapta kutu 1'e döner.

## Kullanım

Kelime ekleme:

    python kart.py ekle ev konut

Kelimeleri kutu ve alfabe sırasına göre listeleme:

    python kart.py liste

Kelimeleri çalışma (her kelime için cevap yazın, girdi biterse program sonucu gösterir):

    python kart.py calis

Kelime silme:

    python kart.py sil ev

## Notlar

- Anlamda virgülle ayrılmış birden çok karşılık yazılabilir (`ev, konut`); bunlardan herhangi biri doğru sayılır.
- Kayıt dosyası bozuksa program `kayıt dosyası okunamadı` mesajı verir ve dosyaya dokunmaz.
- Kutu kuralları `kart_kutu.py` içindedir.
