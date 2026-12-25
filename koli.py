import argparse
import re
from typing import Optional

from koli_yerlestir import yerlestir

_AGIRLIK_DESENI = re.compile(r'\+?[0-9]+')


def _satiri_ayristir(satir: str) -> Optional[tuple[str, int]]:
    konum = satir.rfind(';')
    if konum < 0:
        return None
    ad = satir[:konum].strip()
    agirlik_metni = satir[konum + 1:].strip()
    if not ad or _AGIRLIK_DESENI.fullmatch(agirlik_metni) is None:
        return None
    agirlik = int(agirlik_metni)
    if agirlik <= 0:
        return None
    return ad, agirlik


def calistir(dosya: str, kapasite: int) -> int:
    try:
        with open(dosya, encoding='utf-8') as girdi:
            icerik = girdi.read()
    except FileNotFoundError:
        print('dosya bulunamadı: ' + dosya)
        return 2
    except (OSError, UnicodeDecodeError):
        print('dosya okunamadı: ' + dosya)
        return 2

    esyalar: list[tuple[str, int]] = []
    for numara, satir in enumerate(icerik.splitlines(), start=1):
        if not satir.strip():
            continue
        kayit = _satiri_ayristir(satir)
        if kayit is None:
            print('satır ' + str(numara) + ': geçersiz')
            return 2
        esyalar.append(kayit)

    for ad, agirlik in esyalar:
        if agirlik > kapasite:
            print('sığmıyor: ' + ad)
            return 2

    try:
        koliler = yerlestir(esyalar, kapasite)
    except ValueError as hata:
        print(str(hata))
        return 2

    for numara, koli in enumerate(koliler, start=1):
        adlar = ', '.join(koli['esyalar'])
        koli_agirligi = koli['agirlik']
        print('koli ' + str(numara) + ': ' + adlar + ' (' + str(koli_agirligi) + ' g)')

    toplam_agirlik = sum(agirlik for _, agirlik in esyalar)
    print('toplam: ' + str(len(koliler)) + ' koli, ' + str(toplam_agirlik) + ' g')
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description='Eşyaları kolilere yerleştirir.')
    parser.add_argument('dosya', help='her satırı <ad>;<gram> biçiminde olan UTF-8 metin dosyası')
    parser.add_argument('--kapasite', type=int, required=True, help='bir kolinin en çok taşıyabileceği gram')
    args = parser.parse_args()

    if args.kapasite <= 0:
        parser.error('kapasite pozitif tam sayı olmalı')

    kod = calistir(args.dosya, args.kapasite)
    if kod != 0:
        parser.exit(2)


if __name__ == '__main__':
    main()
