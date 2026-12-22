import argparse
import json
import os

from paylas_hesap import bakiyeler, kurus, odemeler

DOSYA = 'paylas.json'


def _tl(tutar: int) -> str:
    return f'{tutar // 100}.{tutar % 100:02d}'


def _bakiye_metni(tutar: int) -> str:
    if tutar > 0:
        isaret = '+'
    elif tutar < 0:
        isaret = '-'
    else:
        isaret = ''
    return isaret + _tl(abs(tutar))


def _kisi_listesi(metin: str) -> list[str]:
    return [parca.strip() for parca in metin.split(',') if parca.strip()]


def _yukle() -> dict:
    if not os.path.exists(DOSYA):
        return {'sonraki_no': 1, 'harcamalar': []}
    with open(DOSYA, encoding='utf-8') as dosya:
        veri = json.load(dosya)
    if (
        not isinstance(veri, dict)
        or not isinstance(veri.get('sonraki_no'), int)
        or not isinstance(veri.get('harcamalar'), list)
    ):
        raise ValueError('paylas.json bozuk')
    return veri


def _kaydet(veri: dict) -> None:
    gecici = DOSYA + '.tmp'
    with open(gecici, 'w', encoding='utf-8') as dosya:
        json.dump(veri, dosya, ensure_ascii=False, indent=2)
        dosya.flush()
    os.replace(gecici, DOSYA)


def main() -> None:
    parser = argparse.ArgumentParser(prog='paylas.py', description='Ortak harcamaları paylaştırır.')
    alt = parser.add_subparsers(dest='komut', required=True, metavar='komut')

    ekle_p = alt.add_parser('ekle', help='harcama ekle')
    ekle_p.add_argument('odeyen')
    ekle_p.add_argument('tutar')
    ekle_p.add_argument('kisiler')

    alt.add_parser('liste', help='harcamaları listele')
    alt.add_parser('bakiye', help='bakiyeleri göster')
    alt.add_parser('odeme', help='ödemeleri göster')

    sil_p = alt.add_parser('sil', help='harcama sil')
    sil_p.add_argument('no', type=int)

    args = parser.parse_args()

    try:
        veri = _yukle()
    except (OSError, ValueError):
        parser.error('paylas.json okunamadı veya bozuk')
    harcamalar: list[dict] = veri['harcamalar']

    if args.komut == 'ekle':
        odeyen = args.odeyen.strip()
        if not odeyen:
            parser.error('ödeyen boş olamaz')
        try:
            tutar = kurus(args.tutar)
        except ValueError:
            parser.error('geçersiz tutar')
        kisiler = _kisi_listesi(args.kisiler)
        if not kisiler:
            parser.error('en az bir kişi gerekli')
        no = veri['sonraki_no']
        harcamalar.append({'no': no, 'odeyen': odeyen, 'tutar': tutar, 'kisiler': kisiler})
        veri['sonraki_no'] = no + 1
        _kaydet(veri)
        print(f'Harcama #{no} eklendi: {odeyen} {_tl(tutar)} TL')

    elif args.komut == 'liste':
        if not harcamalar:
            print('Henüz harcama yok.')
        for harcama in harcamalar:
            kisi_metni = ', '.join(harcama['kisiler'])
            print(f"#{harcama['no']} {harcama['odeyen']} {_tl(harcama['tutar'])} TL: {kisi_metni}")

    elif args.komut == 'bakiye':
        bakiye = bakiyeler(harcamalar)
        for ad in sorted(bakiye):
            print(f'{ad}: {_bakiye_metni(bakiye[ad])}')

    elif args.komut == 'odeme':
        bakiye = bakiyeler(harcamalar)
        odeme_listesi = odemeler(bakiye)
        if not odeme_listesi:
            print('Herkes ödeşti.')
        for borclu, alacakli, miktar in odeme_listesi:
            print(f'{borclu} -> {alacakli}: {_tl(miktar)}')

    elif args.komut == 'sil':
        no = args.no
        kalan = [harcama for harcama in harcamalar if harcama['no'] != no]
        if len(kalan) == len(harcamalar):
            parser.error('harcama bulunamadı')
        veri['harcamalar'] = kalan
        _kaydet(veri)
        print(f'Harcama #{no} silindi')


if __name__ == '__main__':
    main()
