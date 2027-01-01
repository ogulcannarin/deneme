# Halı saha kiralama programı

İki sahalı halı saha için saatlik kiralama yöneticisi. Yalnızca Python standart kütüphanesi kullanır; rezervasyonlar çalışma klasöründeki `halisaha.db` dosyasında saklanır ve program kapansa da kaybolmaz.

## Kullanım

Tek komut:

    python halisaha_cli.py book 1 'Ali Veli' 2024-05-01 18 1000 200
    python halisaha_cli.py schedule 2024-05-01
    python halisaha_cli.py balance 1

Satır satır etkileşimli mod (komut vermeden başlatın, `quit` ile çıkın):

    python halisaha_cli.py
    book 2 Ali Veli 2024-05-01 18 1000 200
    schedule 2024-05-01
    quit

## Komutlar

- `book <saha> <ad> <YYYY-MM-DD> <saat> <fiyat> <kapora>`: saha 1 veya 2, saat 0 ile 23 arası tam saat. Aynı saha aynı gün ve saatte ikinci kez kiralanamaz.
- `schedule <YYYY-MM-DD>`: o günün rezervasyonlarını saha, sonra saate göre listeler.
- `balance <id>`: kalan borcu (fiyat eksi kapora) gösterir.
- `cancel <id>`: rezervasyonu siler; saha ve saat yeniden boşalır.
