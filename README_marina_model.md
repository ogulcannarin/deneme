# Marina Bağlama Programı

Küçük bir marina için komut satırı programı. Yerler, tekneler, konaklamalar, kullanım, ödeme takibi ve ücret hesabı tutulur. Kayıtlar JSON dosyasında saklanır ve program kapatılıp açıldığında kayıtlar korunur.

## Dosyalar

- marina_model.py: yer, tekne, konaklama ve marina kuralları, JSON kaydetme ve yükleme
- billing.py: konaklama ücret hesabı
- marina.py: komut satırı girişi

## Başlatma

Varsayılan veri dosyası marina.json'dur. Farklı bir dosya için --file seçeneğini kullanın.

Tek komut:

```
python marina.py addberth A1 12
python marina.py addboat 'Deniz Tekne' 9.5 'Ali Yılmaz' '0555 000 00 00'
python marina.py suggest 'Deniz Tekne' 2026-06-01 2026-06-04
python marina.py --file mina.json berths
```

Etkileşimli kullanım için komut vermeden başlatın:

```
python marina.py
addboat Deniz Tekne, 9.5, Ali Yılmaz, 0555 000 00 00
checkin Deniz Tekne, A1, 2026-06-01, 2026-06-04
stays
quit
```

Alanlar virgülle ayrılabilir. Virgül yoksa boşlukla ayrılır ve ad alanları birden çok kelime olabilir.

## Komutlar

- addberth <yer>, <en fazla boy>
- berths
- addboat <ad>, <boy>, <sahip>, <iletişim>
- boats
- suggest <tekne>, <giriş>, <çıkış>
- checkin <tekne>, <yer>, <giriş>, [<çıkış>]
- stays
- usage <konaklama no>, <kWh>, <m3>
- checkout <konaklama no>, <çıkış>
- pay <konaklama no>
- unpaid
- rates [<metre>, <kWh>, <m3>]
- quit

Tarihler YYYY-AA-GG biçimindedir. Konaklama numaraları stays listesindeki sıra numarasıdır. Çıkış günü serbesttir, aynı gün yeni bir tekne gelebilir. Ücret: gün sayısı x tekne boyu x metre ücreti + kWh x elektrik birim ücreti + m3 x su birim ücreti. Gün sayısı en az 1'dir.