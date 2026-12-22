import argparse
import json
import re
from datetime import date
from pathlib import Path
from typing import Any, Optional

from vardiya_hesap import fazla_mesai, sure, yaz

VERI_DOSYASI = Path('vardiyalar.json')
_TARIH_RE = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')
_AY_RE = re.compile(r'[0-9]{4}-[0-9]{2}')
_MOLA_RE = re.compile(r'-?[0-9]+')
_NO_RE = re.compile(r'[0-9]+')
_KAYIT_ANAHTARLARI = ('no', 'tarih', 'baslangic', 'bitis', 'mola', 'dakika')
_BOZUK_MESAJI = 'vardiyalar.json bozuk veya okunamıyor; veri değiştirilmedi'


class VeriHatasi(ValueError):
    pass


def _bos_veri():
    return {'sonraki': 1, 'kayitlar': []}


def _veri_dogrula(veri):
    if not isinstance(veri, dict):
        raise VeriHatasi(_BOZUK_MESAJI)
    sonraki = veri.get('sonraki')
    kayitlar = veri.get('kayitlar')
    if isinstance(sonraki, bool) or not isinstance(sonraki, int):
        raise VeriHatasi(_BOZUK_MESAJI)
    if not isinstance(kayitlar, list):
        raise VeriHatasi(_BOZUK_MESAJI)
    for kayit in kayitlar:
        if not isinstance(kayit, dict):
            raise VeriHatasi(_BOZUK_MESAJI)
        for anahtar in _KAYIT_ANAHTARLARI:
            if anahtar not in kayit:
                raise VeriHatasi(_BOZUK_MESAJI)
        no = kayit['no']
        dakika = kayit['dakika']
        if isinstance(no, bool) or not isinstance(no, int):
            raise VeriHatasi(_BOZUK_MESAJI)
        if isinstance(dakika, bool) or not isinstance(dakika, int):
            raise VeriHatasi(_BOZUK_MESAJI)
        if not isinstance(kayit['tarih'], str):
            raise VeriHatasi(_BOZUK_MESAJI)


def veri_yukle(yol=VERI_DOSYASI):
    if not yol.exists():
        return _bos_veri()
    try:
        metin = yol.read_text(encoding='utf-8')
        veri = json.loads(metin)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as hata:
        raise VeriHatasi(_BOZUK_MESAJI) from hata
    _veri_dogrula(veri)
    en_buyuk = max([kayit['no'] for kayit in veri['kayitlar']], default=0)
    veri['sonraki'] = max(veri['sonraki'], en_buyuk + 1, 1)
    return veri


def veri_kaydet(veri, yol=VERI_DOSYASI):
    metin = json.dumps(veri, ensure_ascii=False, indent=2)
    yol.write_text(metin, encoding='utf-8')


def _tarih_dogrula(metin):
    if _TARIH_RE.fullmatch(metin) is None:
        raise ValueError(f'geçersiz tarih: {metin} (YYYY-AA-GG bekleniyor)')
    yil, ay, gun = (int(parca) for parca in metin.split('-'))
    try:
        date(yil, ay, gun)
    except ValueError as hata:
        raise ValueError(f'geçersiz tarih: {metin} (takvimde yok)') from hata


def _ay_dogrula(metin):
    if _AY_RE.fullmatch(metin) is None or not 1 <= int(metin[5:7]) <= 12:
        raise ValueError(f'geçersiz ay: {metin} (YYYY-AA bekleniyor)')


def _ekle_ayikla(parcalar):
    tarih = None
    saatler = []
    for parca in parcalar:
        if ':' in parca:
            saatler.extend(parca.split('-'))
        elif tarih is None:
            tarih = parca
        else:
            raise ValueError('yalnız bir tarih verilebilir')
    if tarih is None:
        raise ValueError('tarih eksik (YYYY-AA-GG)')
    if len(saatler) != 2:
        raise ValueError('başlangıç ve bitiş saati verilmeli (SS:DD)')
    return tarih, saatler[0], saatler[1]


def _mola_cevir(metin):
    if metin is None:
        return 0
    if _MOLA_RE.fullmatch(metin) is None:
        raise ValueError(f'geçersiz mola: {metin} (dakika tam sayı olmalı)')
    return int(metin)


def _ay_kayitlari(kayitlar, ay):
    return [kayit for kayit in kayitlar if kayit['tarih'][:7] == ay]


def _sirala(kayit):
    return (kayit['tarih'], kayit['baslangic'])


def komut_ekle(parcalar, mola_metni, yol=VERI_DOSYASI):
    tarih, bas, bit = _ekle_ayikla(parcalar)
    _tarih_dogrula(tarih)
    mola = _mola_cevir(mola_metni)
    dakika = sure(bas, bit, mola)
    veri = veri_yukle(yol)
    kayitlar = veri['kayitlar']
    for kayit in kayitlar:
        if kayit['tarih'] == tarih and kayit['baslangic'] == bas:
            raise ValueError('bu vardiya zaten var')
    no = veri['sonraki']
    kayitlar.append({
        'no': no,
        'tarih': tarih,
        'baslangic': bas,
        'bitis': bit,
        'mola': mola,
        'dakika': dakika,
    })
    veri['sonraki'] = no + 1
    veri_kaydet(veri, yol)
    sure_metni = yaz(dakika)
    return [f'{no}. {tarih} {sure_metni}']


def komut_liste(ay, yol=VERI_DOSYASI):
    if ay is not None:
        _ay_dogrula(ay)
    veri = veri_yukle(yol)
    if ay is None:
        secilen = veri['kayitlar']
    else:
        secilen = _ay_kayitlari(veri['kayitlar'], ay)
    if not secilen:
        return ['Kayıt yok.']
    satirlar = []
    for kayit in sorted(secilen, key=_sirala):
        no = kayit['no']
        tarih = kayit['tarih']
        bas = kayit['baslangic']
        bit = kayit['bitis']
        sure_metni = yaz(kayit['dakika'])
        satir = f'{no}. {tarih} {bas}-{bit} {sure_metni}'
        fm = fazla_mesai(kayit['dakika'])
        if fm > 0:
            fm_metni = yaz(fm)
            satir = satir + f' (+{fm_metni})'
        satirlar.append(satir)
    return satirlar


def komut_ozet(ay, yol=VERI_DOSYASI):
    _ay_dogrula(ay)
    secilen = _ay_kayitlari(veri_yukle(yol)['kayitlar'], ay)
    adet = len(secilen)
    toplam = sum(kayit['dakika'] for kayit in secilen)
    fm_toplam = sum(fazla_mesai(kayit['dakika']) for kayit in secilen)
    toplam_metni = yaz(toplam)
    fm_metni = yaz(fm_toplam)
    return [f'vardiya: {adet}', f'toplam: {toplam_metni}', f'fazla mesai: {fm_metni}']


def komut_sil(no_metni, yol=VERI_DOSYASI):
    if _NO_RE.fullmatch(no_metni) is None:
        raise ValueError('kayıt bulunamadı')
    no = int(no_metni)
    veri = veri_yukle(yol)
    kalan = [kayit for kayit in veri['kayitlar'] if kayit['no'] != no]
    if len(kalan) == len(veri['kayitlar']):
        raise ValueError('kayıt bulunamadı')
    veri['kayitlar'] = kalan
    veri_kaydet(veri, yol)
    return [f'silindi: {no}']


def _parser():
    ana = argparse.ArgumentParser(prog='vardiya.py', description='Çalışma vardiyalarını kaydeder.')
    alt = ana.add_subparsers(dest='komut', metavar='komut', required=True)
    ekle_p = alt.add_parser('ekle', help='vardiya ekler')
    ekle_p.add_argument('parcalar', nargs='+', metavar='tarih_ve_saatler')
    ekle_p.add_argument('--mola', default=None, metavar='DAKIKA')
    liste_p = alt.add_parser('liste', help='kayıtları listeler')
    liste_p.add_argument('--ay', default=None, metavar='YYYY-AA')
    ozet_p = alt.add_parser('ozet', help='aylık özet verir')
    ozet_p.add_argument('ay', metavar='YYYY-AA')
    sil_p = alt.add_parser('sil', help='kayıt siler')
    sil_p.add_argument('no', metavar='no')
    return ana


def main(argv: Optional[list] = None) -> None:
    ana = _parser()
    args = ana.parse_args(argv)
    satirlar: list = []
    try:
        if args.komut == 'ekle':
            satirlar = komut_ekle(args.parcalar, args.mola)
        elif args.komut == 'liste':
            satirlar = komut_liste(args.ay)
        elif args.komut == 'ozet':
            satirlar = komut_ozet(args.ay)
        else:
            satirlar = komut_sil(args.no)
    except (ValueError, OSError) as hata:
        ana.error(str(hata))
    for satir in satirlar:
        print(satir)


if __name__ == '__main__':
    main()
