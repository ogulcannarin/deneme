'''Komut satırından koşu kaydı tutan program.'''
import argparse
import json
import os
from decimal import Decimal
from typing import Any, Optional

from kosu_hesap import (
    ay_dogrula,
    mesafe_coz,
    ozet,
    sure_saniye,
    sure_yazi,
    tarih_dogrula,
    tempo,
    tempo_saniye,
)

KAYIT_DOSYASI = 'kosu.json'
BOS_MESAJ = 'Kayıtlı koşu yok.'
_IKI_ONDALIK = Decimal('0.01')


def _km_degeri(kayit: dict[str, Any]) -> Decimal:
    return Decimal(str(kayit['km'])).quantize(_IKI_ONDALIK)


def _kayit_dogrula(kayit: Any) -> dict[str, Any]:
    if not isinstance(kayit, dict):
        raise ValueError('kosu.json bozuk: kayıt sözlük değil')
    tarih = kayit.get('tarih')
    km = kayit.get('km')
    saniye = kayit.get('saniye')
    if not isinstance(tarih, str):
        raise ValueError('kosu.json bozuk: tarih eksik')
    try:
        tarih_dogrula(tarih)
    except ValueError:
        raise ValueError('kosu.json bozuk: geçersiz tarih kaydı') from None
    if isinstance(km, bool) or not isinstance(km, (int, float)) or not 0 < km < 1e12:
        raise ValueError('kosu.json bozuk: geçersiz mesafe kaydı')
    if isinstance(saniye, bool) or not isinstance(saniye, int) or saniye <= 0:
        raise ValueError('kosu.json bozuk: geçersiz süre kaydı')
    return {'tarih': tarih, 'km': float(km), 'saniye': saniye}


def kayitlari_oku() -> list[dict[str, Any]]:
    if not os.path.exists(KAYIT_DOSYASI):
        return []
    try:
        with open(KAYIT_DOSYASI, 'r', encoding='utf-8') as dosya:
            veri = json.load(dosya)
    except ValueError:
        raise ValueError('kosu.json bozuk: okunamadı') from None
    if not isinstance(veri, dict) or not isinstance(veri.get('kosular'), list):
        raise ValueError('kosu.json bozuk: kosular listesi yok')
    return [_kayit_dogrula(kayit) for kayit in veri['kosular']]


def kayitlari_yaz(kayitlar: list[dict[str, Any]]) -> None:
    gecici = KAYIT_DOSYASI + '.tmp'
    with open(gecici, 'w', encoding='utf-8') as dosya:
        json.dump({'kosular': kayitlar}, dosya, ensure_ascii=False, indent=2)
        dosya.flush()
        os.fsync(dosya.fileno())
    os.replace(gecici, KAYIT_DOSYASI)


def _ekle(args: argparse.Namespace) -> None:
    tarih = tarih_dogrula(args.tarih)
    km = mesafe_coz(args.km)
    saniye = sure_saniye(args.sure)
    kayitlar = kayitlari_oku()
    kayitlar.append({'tarih': tarih, 'km': float(km), 'saniye': saniye})
    kayitlari_yaz(kayitlar)
    km_metni = f'{km:.2f}'
    sure_metni = sure_yazi(saniye)
    tempo_metni = tempo(km, saniye)
    print(f'Koşu eklendi: {tarih} {km_metni} km {sure_metni} (tempo {tempo_metni} /km)')


def _liste() -> None:
    kayitlar = sorted(kayitlari_oku(), key=lambda kayit: kayit['tarih'])
    if not kayitlar:
        print(BOS_MESAJ)
        return
    for kayit in kayitlar:
        tarih = kayit['tarih']
        km_metni = f'{_km_degeri(kayit):.2f}'
        sure_metni = sure_yazi(kayit['saniye'])
        tempo_metni = tempo(_km_degeri(kayit), kayit['saniye'])
        print(f'{tarih} | {km_metni} km | {sure_metni} | {tempo_metni} /km')


def _ozet(ay: Optional[str]) -> None:
    kayitlar = kayitlari_oku()
    if ay is not None:
        ay_dogrula(ay)
        kayitlar = [kayit for kayit in kayitlar if kayit['tarih'][:7] == ay]
    if not kayitlar:
        print(BOS_MESAJ)
        return
    sonuc = ozet(kayitlar)
    adet = sonuc['adet']
    toplam_km = sonuc['toplam_km']
    toplam_saniye = sonuc['toplam_saniye']
    ortalama = sonuc['ortalama_tempo']
    km_metni = f'{toplam_km:.2f}'
    sure_metni = sure_yazi(toplam_saniye)
    print(f'Toplam: {adet} koşu, {km_metni} km, {sure_metni}')
    print(f'Ortalama tempo: {ortalama} /km')


def _rekor() -> None:
    kayitlar = kayitlari_oku()
    if not kayitlar:
        print(BOS_MESAJ)
        return
    hizli = min(
        kayitlar,
        key=lambda kayit: (tempo_saniye(_km_degeri(kayit), kayit['saniye']), kayit['tarih']),
    )
    uzun = min(kayitlar, key=lambda kayit: (-_km_degeri(kayit), kayit['tarih']))
    hizli_tarih = hizli['tarih']
    hizli_tempo = tempo(_km_degeri(hizli), hizli['saniye'])
    uzun_tarih = uzun['tarih']
    uzun_km = f'{_km_degeri(uzun):.2f}'
    print(f'En hızlı: {hizli_tarih} {hizli_tempo} /km')
    print(f'En uzun: {uzun_tarih} {uzun_km} km')


def _olustur_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='kosu.py', description='Koşu günlüğü')
    altkomutlar = parser.add_subparsers(dest='komut', required=True, metavar='komut')
    ekle_parser = altkomutlar.add_parser('ekle', help='koşu ekle')
    ekle_parser.add_argument('tarih')
    ekle_parser.add_argument('km')
    ekle_parser.add_argument('sure')
    altkomutlar.add_parser('liste', help='koşuları listele')
    ozet_parser = altkomutlar.add_parser('ozet', help='özet göster')
    ozet_parser.add_argument('--ay', default=None)
    altkomutlar.add_parser('rekor', help='rekorları göster')
    return parser


def main() -> None:
    parser = _olustur_parser()
    args = parser.parse_args()
    try:
        if args.komut == 'ekle':
            _ekle(args)
        elif args.komut == 'liste':
            _liste()
        elif args.komut == 'ozet':
            _ozet(args.ay)
        else:
            _rekor()
    except ValueError as hata:
        parser.error(str(hata))
    except OSError:
        parser.error('kosu.json dosyasına erişilemedi')


if __name__ == '__main__':
    main()
