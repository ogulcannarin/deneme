"""Komut satırından sunucu günlüğü dosyasını özetler."""

import argparse
import re

from gunluk_oku import oku, say

_GUN_RE = re.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _dosyayi_oku(parser: argparse.ArgumentParser, dosya: str) -> str:
    try:
        with open(dosya, encoding="utf-8") as handle:
            return handle.read()
    except FileNotFoundError:
        parser.error(f"dosya bulunamadı: {dosya}")
    except UnicodeDecodeError:
        parser.error(f"dosya UTF-8 değil: {dosya}")
    except OSError:
        parser.error(f"dosya okunamadı: {dosya}")
    return ""


def main() -> None:
    parser = argparse.ArgumentParser(description="Sunucu günlüğünü özetler.")
    parser.add_argument("dosya", help="UTF-8 günlük dosyası")
    parser.add_argument("--gun", default=None, help="YYYY-AA-GG biçiminde tek gün")
    parser.add_argument("--hatalar", action="store_true", help="HATA kayıtlarını listele")
    args = parser.parse_args()

    if args.gun is not None and _GUN_RE.fullmatch(args.gun) is None:
        parser.error("geçersiz tarih (YYYY-AA-GG bekleniyor): " + args.gun)

    metin = _dosyayi_oku(parser, args.dosya)
    kayitlar, bozuk = oku(metin)
    if args.gun is not None:
        kayitlar = [kayit for kayit in kayitlar if kayit["tarih"] == args.gun]

    sayim = say(kayitlar)
    bilgi = sayim["BİLGİ"]
    uyari = sayim["UYARI"]
    hata = sayim["HATA"]
    bozuk_sayi = len(bozuk)
    print(f"BİLGİ: {bilgi}")
    print(f"UYARI: {uyari}")
    print(f"HATA: {hata}")
    print(f"bozuk: {bozuk_sayi}")

    if args.hatalar:
        for kayit in kayitlar:
            if kayit["seviye"] == "HATA":
                print(f"{kayit['tarih']} {kayit['saat']} {kayit['mesaj']}")


if __name__ == "__main__":
    main()
