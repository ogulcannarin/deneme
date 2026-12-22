import argparse
import json
import os

from yapilacak_defter import Defter

DOSYA = 'isler.json'


def _yukle() -> Defter:
    if not os.path.exists(DOSYA):
        return Defter()
    with open(DOSYA, encoding='utf-8') as dosya:
        veri = json.load(dosya)
    isler = [
        (int(kayit['no']), str(kayit['metin']), bool(kayit['bitti']))
        for kayit in veri.get('isler', [])
    ]
    return Defter(isler=isler, sonraki_no=int(veri.get('sonraki_no', 1)))


def _kaydet(defter: Defter) -> None:
    veri = {
        'sonraki_no': defter.sonraki_no,
        'isler': [
            {'no': no, 'metin': metin, 'bitti': bitti}
            for no, metin, bitti in defter.isler()
        ],
    }
    gecici = DOSYA + '.tmp'
    with open(gecici, 'w', encoding='utf-8') as dosya:
        json.dump(veri, dosya, ensure_ascii=False, indent=2)
    os.replace(gecici, DOSYA)


def _komut_isle(defter: Defter, satir: str) -> tuple[list[str], bool]:
    parcalar = satir.split(None, 1)
    komut = parcalar[0]
    arg = parcalar[1].strip() if len(parcalar) > 1 else ''

    if komut == 'ekle':
        if not arg:
            return ['hata: metin gerekli'], False
        no = defter.ekle(arg)
        return [f'{no}. eklendi'], True

    if komut in ('bitir', 'sil'):
        if not arg:
            return ['hata: numara gerekli'], False
        try:
            no = int(arg.split()[0])
        except ValueError:
            return ['hata: numara gerekli'], False
        if komut == 'bitir':
            try:
                defter.bitir(no)
            except KeyError:
                return ['hata: iş bulunamadı'], False
            except ValueError:
                return ['hata: iş zaten bitmiş'], False
            return [f'{no}. bitti'], True
        try:
            defter.sil(no)
        except KeyError:
            return ['hata: iş bulunamadı'], False
        return [f'{no}. silindi'], True

    if komut == 'liste':
        isler = defter.isler()
        if not isler:
            return ['İş yok.'], False
        satirlar = []
        for no, metin, bitti in isler:
            isaret = 'x' if bitti else ' '
            satirlar.append(f'[{isaret}] {no}. {metin}')
        return satirlar, False

    if komut == 'geri':
        try:
            defter.geri()
        except ValueError:
            return ['hata: geri alınacak işlem yok'], False
        return ['geri alındı'], True

    return ['hata: bilinmeyen komut'], False


def _dongu(defter: Defter) -> None:
    while True:
        try:
            satir = input()
        except EOFError:
            return
        satir = satir.strip()
        if not satir:
            continue
        if satir == 'cik':
            return
        satirlar, degisti = _komut_isle(defter, satir)
        for cikti in satirlar:
            print(cikti)
        if degisti:
            _kaydet(defter)


def main() -> None:
    parser = argparse.ArgumentParser(description='Satır satır yapılacaklar programı.')
    parser.parse_args()
    defter = _yukle()
    _dongu(defter)


if __name__ == '__main__':
    main()
