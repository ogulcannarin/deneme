import argparse
import re

from kasa_fis import Fis, kurus_metni, tutari_coz

_TAM_SAYI_RE = re.compile(r'[0-9]+')


def _fiyat_gecerli_mi(metin: str) -> bool:
    try:
        tutari_coz(metin)
    except ValueError:
        return False
    return True


def _ekle_coz(args: list[str]) -> tuple[str, int, int]:
    if len(args) < 2:
        raise ValueError('ekle için ad ve fiyat gerekli')
    if len(args) >= 3 and _TAM_SAYI_RE.fullmatch(args[-1]) and _fiyat_gecerli_mi(args[-2]):
        adet = int(args[-1])
        fiyat_metni = args[-2]
        ad_parcalari = args[:-2]
    else:
        adet = 1
        fiyat_metni = args[-1]
        ad_parcalari = args[:-1]
    try:
        kurus = tutari_coz(fiyat_metni)
    except ValueError:
        raise ValueError(f'geçersiz fiyat: {fiyat_metni}') from None
    return ' '.join(ad_parcalari), kurus, adet


def _ekle(fis: Fis, args: list[str]) -> None:
    try:
        ad, kurus, adet = _ekle_coz(args)
        ad_adi, toplam_adet, tutar = fis.ekle(ad, kurus, adet)
    except ValueError as hata:
        print(f'hata: {hata}')
        return
    print(f'{ad_adi} x{toplam_adet} = {kurus_metni(tutar)}')


def _cikar(fis: Fis, args: list[str]) -> None:
    if not args:
        print('hata: cikar için ürün adı gerekli')
        return
    try:
        ad = fis.cikar(' '.join(args))
    except KeyError:
        print('hata: ürün fişte yok')
        return
    print(f'çıkarıldı: {ad}')


def _indirim(fis: Fis, args: list[str]) -> None:
    if len(args) != 1 or not _TAM_SAYI_RE.fullmatch(args[0]):
        print('hata: indirim için 0-100 arası tam sayı yüzde gerekli')
        return
    yuzde = int(args[0])
    try:
        fis.indirim(yuzde)
    except ValueError as hata:
        print(f'hata: {hata}')
        return
    print(f'indirim: %{yuzde}')


def _fis_goster(fis: Fis) -> None:
    satirlar = fis.satirlar()
    if not satirlar:
        print('Fiş boş.')
        return
    for ad, adet, tutar in satirlar:
        print(f'{ad} x{adet} = {kurus_metni(tutar)}')
    indirim = fis.indirim_tutari()
    if indirim > 0:
        print(f'indirim: -{kurus_metni(indirim)}')
    print(f'toplam: {kurus_metni(fis.toplam())}')


def _ode(fis: Fis, args: list[str]) -> Fis:
    if not fis.satirlar():
        print('hata: fiş boş')
        return fis
    if len(args) != 1:
        print('hata: ode için tek tutar gerekli')
        return fis
    try:
        verilen = tutari_coz(args[0])
    except ValueError:
        print('hata: geçersiz tutar')
        return fis
    if verilen <= 0:
        print('hata: tutar pozitif olmalı')
        return fis
    toplam = fis.toplam()
    if verilen < toplam:
        print('hata: yetersiz tutar')
        return fis
    print(f'para üstü: {kurus_metni(verilen - toplam)}')
    return Fis()


def _komut(fis: Fis, komut: str, args: list[str]) -> Fis:
    if komut == 'ekle':
        _ekle(fis, args)
    elif komut == 'cikar':
        _cikar(fis, args)
    elif komut == 'indirim':
        _indirim(fis, args)
    elif komut == 'fis':
        _fis_goster(fis)
    elif komut == 'ode':
        return _ode(fis, args)
    else:
        print(f'hata: bilinmeyen komut: {komut}')
    return fis


def main() -> None:
    parser = argparse.ArgumentParser(description='Kantin kasa programı. Komutlar satır satır okunur; çıkmak için cik yazın.')
    parser.parse_args()
    fis = Fis()
    while True:
        try:
            satir = input()
        except EOFError:
            break
        parcalar = satir.split()
        if not parcalar:
            continue
        komut = parcalar[0]
        if komut == 'cik':
            break
        fis = _komut(fis, komut, parcalar[1:])


if __name__ == '__main__':
    main()
