import argparse
import sqlite3
from typing import Any

from randevu_db import CakismaHatasi, Takvim

VERITABANI_DOSYASI = 'randevu.db'


def _tam_sayi(metin: str, mesaj: str) -> int:
    """Metni tam sayıya çevirir; çevrilemezse verilen mesajla ValueError fırlatır."""
    try:
        return int(metin)
    except ValueError:
        raise ValueError(mesaj) from None


def _bulunamadi(metin: str) -> ValueError:
    """Olmayan randevu numarası için 'randevu bulunamadı' hatası üretir."""
    return ValueError('randevu bulunamadı: ' + metin)


def _satir(randevu: dict[str, Any]) -> str:
    """Bir randevu sözlüğünü '#no SS:DD-SS:DD başlık' biçiminde metne çevirir."""
    no = randevu['id']
    saat = randevu['saat']
    bitis = randevu['bitis']
    baslik = randevu['baslik']
    return f'#{no} {saat}-{bitis} {baslik}'


def _parser() -> argparse.ArgumentParser:
    """Komut satırı argümanlarını tanımlayan ayrıştırıcıyı oluşturup döndürür."""
    parser = argparse.ArgumentParser(prog='randevu.py', description='Randevu takvimi')
    altkomutlar = parser.add_subparsers(dest='komut', metavar='komut', required=True)

    ekle = altkomutlar.add_parser('ekle', help='randevu ekle')
    ekle.add_argument('tarih')
    ekle.add_argument('saat')
    ekle.add_argument('sure')
    ekle.add_argument('baslik', nargs='+')

    gun = altkomutlar.add_parser('gun', help='bir günün randevuları')
    gun.add_argument('tarih')

    ertele = altkomutlar.add_parser('ertele', help='randevuyu başka zamana taşı')
    ertele.add_argument('no')
    ertele.add_argument('tarih')
    ertele.add_argument('saat')

    sil = altkomutlar.add_parser('sil', help='randevuyu sil')
    sil.add_argument('no')

    bos = altkomutlar.add_parser('bos', help='boş zaman aralıkları')
    bos.add_argument('tarih')
    return parser


def _calistir(takvim: Takvim, args: argparse.Namespace) -> None:
    """Ayrıştırılmış komutu Takvim üzerinde çalıştırır ve çıktıyı yazdırır."""
    if args.komut == 'ekle':
        sure = _tam_sayi(args.sure, 'geçersiz süre')
        baslik_metni = ' '.join(args.baslik)
        no = takvim.ekle(args.tarih, args.saat, sure, baslik_metni)
        randevu = takvim.bul(no)
        tarih = randevu['tarih']
        saat = randevu['saat']
        bitis = randevu['bitis']
        baslik = randevu['baslik']
        print(f'Randevu #{no}: {tarih} {saat}-{bitis} {baslik}')
    elif args.komut == 'gun':
        randevular = takvim.gun(args.tarih)
        if not randevular:
            print('Bu gün randevu yok.')
        for randevu in randevular:
            print(_satir(randevu))
    elif args.komut == 'ertele':
        no = _tam_sayi(args.no, 'randevu bulunamadı: ' + args.no)
        try:
            takvim.ertele(no, args.tarih, args.saat)
        except KeyError:
            raise _bulunamadi(args.no) from None
        randevu = takvim.bul(no)
        tarih = randevu['tarih']
        saat = randevu['saat']
        bitis = randevu['bitis']
        print(f'Randevu #{no} ertelendi: {tarih} {saat}-{bitis}')
    elif args.komut == 'sil':
        no = _tam_sayi(args.no, 'randevu bulunamadı: ' + args.no)
        try:
            takvim.sil(no)
        except KeyError:
            raise _bulunamadi(args.no) from None
        print(f'Randevu #{no} silindi')
    elif args.komut == 'bos':
        araliklar = takvim.bos_araliklar(args.tarih)
        if not araliklar:
            print('Boş zaman yok.')
        for baslangic, bitis in araliklar:
            print(f'{baslangic}-{bitis}')


def main() -> None:
    """Programın giriş noktası: argümanları okur, komutu çalıştırır, hatada çıkış kodu 2 ile biter."""
    parser = _parser()
    args = parser.parse_args()
    try:
        takvim = Takvim(VERITABANI_DOSYASI)
    except sqlite3.Error:
        parser.error('veritabanı açılamadı')
    hata_mesaji: str | None = None
    try:
        _calistir(takvim, args)
    except CakismaHatasi as hata:
        no = hata.randevu['id']
        saat = hata.randevu['saat']
        bitis = hata.randevu['bitis']
        baslik = hata.randevu['baslik']
        hata_mesaji = f'çakışma: #{no} {saat}-{bitis} {baslik}'
    except ValueError as hata:
        hata_mesaji = str(hata)
    except sqlite3.Error:
        hata_mesaji = 'veritabanı hatası'
    finally:
        takvim.kapat()
    if hata_mesaji is not None:
        parser.error(hata_mesaji)


if __name__ == '__main__':
    main()
