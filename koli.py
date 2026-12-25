"""Eşyaları kolilere yerleştiren komut satırı programı."""

import argparse
import re

from koli_yerlestir import yerlestir

KAPASITE_DESENI = re.compile(r"[0-9]+")
AGIRLIK_DESENI = re.compile(r"[0-9]+")


class _ArgumentError(ValueError):
    """Komut satırı kullanım hatası; traceback üretmeden kodla dönülür."""


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise _ArgumentError(message)


def _kur_parser() -> _Parser:
    parser = _Parser(prog="koli.py", description="Eşyaları kolilere yerleştirir.")
    parser.add_argument("dosya")
    parser.add_argument("--kapasite", required=True)
    return parser


def _kapasiteyi_coz(metin: str) -> int | None:
    if not KAPASITE_DESENI.fullmatch(metin):
        return None
    deger = int(metin)
    if deger <= 0:
        return None
    return deger


def _satir_ayikla(satir: str) -> tuple[str, int] | None:
    ad, ayirac, agirlik_metni = satir.rpartition(";")
    if not ayirac:
        return None
    ad = ad.strip()
    agirlik_metni = agirlik_metni.strip()
    if not ad or not AGIRLIK_DESENI.fullmatch(agirlik_metni):
        return None
    agirlik = int(agirlik_metni)
    if agirlik <= 0:
        return None
    return ad, agirlik


def main(argv: list[str] | None = None) -> int:
    parser = _kur_parser()
    try:
        args = parser.parse_args(argv)
    except _ArgumentError:
        return 2

    kapasite = _kapasiteyi_coz(args.kapasite)
    if kapasite is None:
        return 2

    try:
        with open(args.dosya, encoding="utf-8") as dosya:
            metin = dosya.read()
    except FileNotFoundError:
        print(f"dosya bulunamadı: {args.dosya}")
        return 2
    except UnicodeDecodeError:
        print(f"dosya okunamadı (UTF-8 değil): {args.dosya}")
        return 2
    except OSError:
        print(f"dosya okunamadı: {args.dosya}")
        return 2

    esyalar: list[tuple[str, int]] = []
    for satir_no, ham in enumerate(metin.split("\n"), start=1):
        satir = ham.strip()
        if not satir:
            continue
        esya = _satir_ayikla(satir)
        if esya is None:
            print(f"satır {satir_no}: geçersiz")
            return 2
        esyalar.append(esya)

    for ad, agirlik in esyalar:
        if agirlik > kapasite:
            print(f"sığmıyor: {ad}")
            return 2

    try:
        koliler = yerlestir(esyalar, kapasite)
    except ValueError:
        print("yerleştirme yapılamadı")
        return 2

    for no, koli in enumerate(koliler, start=1):
        adlar = ", ".join(koli["esyalar"])
        print(f"koli {no}: {adlar} ({koli['agirlik']} g)")

    toplam_agirlik = sum(agirlik for _, agirlik in esyalar)
    print(f"toplam: {len(koliler)} koli, {toplam_agirlik} g")
    return 0


if __name__ == "__main__":
    kod = main()
    if kod == 2:
        argparse.ArgumentParser().exit(2)
