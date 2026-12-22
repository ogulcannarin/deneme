import argparse
import json
import os
from typing import Any

from kart_kutu import dogru_mu, sira_anahtari, yeni_kutu

KAYIT_DOSYASI = 'kartlar.json'
GECICI_DOSYA = 'kartlar.json.tmp'
OKUMA_HATASI = 'kayıt dosyası okunamadı'
YAZMA_HATASI = 'kayıt dosyası yazılamadı'
ZORUNLU_ALANLAR = ('kelime', 'anlam', 'kutu')


class KartHatasi(Exception):
    pass


def _kayitlari_dogrula(veri: object) -> list[dict[str, Any]]:
    if not isinstance(veri, list):
        raise KartHatasi(OKUMA_HATASI)
    gorulen: set[str] = set()
    for kayit in veri:
        if not isinstance(kayit, dict):
            raise KartHatasi(OKUMA_HATASI)
        for alan in ZORUNLU_ALANLAR:
            if alan not in kayit:
                raise KartHatasi(OKUMA_HATASI)
        kelime = kayit['kelime']
        anlam = kayit['anlam']
        kutu = kayit['kutu']
        if not isinstance(kelime, str) or not kelime.strip():
            raise KartHatasi(OKUMA_HATASI)
        if not isinstance(anlam, str) or not anlam.strip():
            raise KartHatasi(OKUMA_HATASI)
        if isinstance(kutu, bool) or not isinstance(kutu, int) or not 1 <= kutu <= 5:
            raise KartHatasi(OKUMA_HATASI)
        if kelime in gorulen:
            raise KartHatasi(OKUMA_HATASI)
        gorulen.add(kelime)
    return veri


def _kayitlari_oku() -> list[dict[str, Any]]:
    if not os.path.exists(KAYIT_DOSYASI):
        return []
    try:
        with open(KAYIT_DOSYASI, encoding='utf-8') as dosya:
            veri = json.load(dosya)
    except (OSError, ValueError):
        raise KartHatasi(OKUMA_HATASI)
    return _kayitlari_dogrula(veri)


def _kayitlari_yaz(kayitlar: list[dict[str, Any]]) -> None:
    try:
        with open(GECICI_DOSYA, 'w', encoding='utf-8') as dosya:
            json.dump(kayitlar, dosya, ensure_ascii=False, indent=2)
        os.replace(GECICI_DOSYA, KAYIT_DOSYASI)
    except OSError:
        raise KartHatasi(YAZMA_HATASI)


def _sirali(kayitlar: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        kayitlar,
        key=lambda kayit: (kayit['kutu'], sira_anahtari(kayit['kelime']), kayit['kelime']),
    )


def _ekle(args: list[str]) -> None:
    if len(args) < 2:
        raise KartHatasi('eksik argüman: ekle <kelime> <anlam>')
    kelime = args[0].strip()
    anlam = ' '.join(args[1:]).strip()
    if not kelime or not anlam:
        raise KartHatasi('eksik argüman: ekle <kelime> <anlam>')
    kayitlar = _kayitlari_oku()
    if any(kayit['kelime'] == kelime for kayit in kayitlar):
        raise KartHatasi('kelime zaten var')
    kayitlar.append({'kelime': kelime, 'anlam': anlam, 'kutu': 1})
    _kayitlari_yaz(kayitlar)
    print('eklendi: ' + kelime)


def _liste(args: list[str]) -> None:
    if args:
        raise KartHatasi('liste komutu argüman almaz')
    kayitlar = _kayitlari_oku()
    if not kayitlar:
        print('Kelime yok.')
        return
    for kayit in _sirali(kayitlar):
        print(str(kayit['kutu']) + ' ' + kayit['kelime'] + ' = ' + kayit['anlam'])


def _calis(args: list[str]) -> None:
    if args:
        raise KartHatasi('calis komutu argüman almaz')
    kayitlar = _kayitlari_oku()
    if not kayitlar:
        print('Kelime yok.')
        return
    sorulan = 0
    dogru_sayisi = 0
    for kayit in _sirali(kayitlar):
        print(kayit['kelime'] + '?')
        try:
            cevap = input()
        except EOFError:
            break
        sorulan += 1
        if dogru_mu(cevap, kayit['anlam']):
            print('doğru')
            dogru_sayisi += 1
            kayit['kutu'] = yeni_kutu(kayit['kutu'], True)
        else:
            print('yanlış: ' + kayit['anlam'])
            kayit['kutu'] = yeni_kutu(kayit['kutu'], False)
        _kayitlari_yaz(kayitlar)
    print('sonuç: ' + str(dogru_sayisi) + '/' + str(sorulan))


def _sil(args: list[str]) -> None:
    kelime = ' '.join(args).strip()
    if not kelime:
        raise KartHatasi('eksik argüman: sil <kelime>')
    kayitlar = _kayitlari_oku()
    if not any(kayit['kelime'] == kelime for kayit in kayitlar):
        raise KartHatasi('kelime bulunamadı')
    kalanlar = [kayit for kayit in kayitlar if kayit['kelime'] != kelime]
    _kayitlari_yaz(kalanlar)
    print('silindi: ' + kelime)


def _calistir(komut: str, args: list[str]) -> None:
    if komut == 'ekle':
        _ekle(args)
    elif komut == 'liste':
        _liste(args)
    elif komut == 'calis':
        _calis(args)
    elif komut == 'sil':
        _sil(args)
    else:
        raise KartHatasi('bilinmeyen komut: ' + komut)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog='kart.py',
        description='Kutu yöntemiyle yabancı dil kelime çalışma programı.',
    )
    parser.add_argument('komut', help='ekle, liste, calis veya sil')
    parser.add_argument('argumanlar', nargs='*', help='komuta ait argümanlar')
    ns = parser.parse_args(argv)
    try:
        _calistir(ns.komut, ns.argumanlar)
    except KartHatasi as hata:
        parser.error(str(hata))
    except KeyboardInterrupt:
        print()


if __name__ == '__main__':
    main()
