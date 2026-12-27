"""Komut satırı harcama takip programı: ekle, listele ve toplam komutları."""
import argparse
import datetime
import os
import re
from decimal import Decimal
from typing import Optional

from expense_store import ExpenseStore

VARSAYILAN_DOSYA = "harcamalar.txt"
_AY_DESENI = re.compile(r"([0-9]{4})-(0[1-9]|1[0-2])")


def kayit_dosyasi() -> str:
    return os.environ.get("EXPENSE_FILE", VARSAYILAN_DOSYA)


def bugun() -> datetime.date:
    return datetime.date.today()


def _ay_coz(metin: str) -> tuple[int, int]:
    eslesme = _AY_DESENI.fullmatch(metin)
    if eslesme is None:
        raise ValueError(f"Ay YYYY-AA biçiminde olmalı (örn. 2024-03): {metin!r}")
    return int(eslesme.group(1)), int(eslesme.group(2))


def _listele(store: ExpenseStore) -> None:
    kayitlar = store.entries()
    if not kayitlar:
        print("Henüz harcama yok.")
        return
    for tarih, tutar, aciklama in kayitlar:
        print(f"{tarih} {tutar} {aciklama}")


def _toplam(store: ExpenseStore, ay: Optional[str]) -> None:
    if ay is None:
        simdi = bugun()
        yil, ay_no = simdi.year, simdi.month
    else:
        yil, ay_no = _ay_coz(ay)
    toplam = store.month_total(yil, ay_no).quantize(Decimal("0.01"))
    metin = str(toplam).replace(".", ",")
    if ay is None:
        print(f"Bu ayın toplamı: {metin}")
    else:
        print(f"{ay} ayının toplamı: {metin}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="harcama.py",
        description="Harcamalarınızı kaydedin ve ay sonu toplamını görün.",
    )
    komutlar = parser.add_subparsers(dest="komut", metavar="komut", required=True)
    ekle = komutlar.add_parser("ekle", help="yeni harcama ekler")
    ekle.add_argument("tutar", help="örn. 12,50")
    ekle.add_argument("aciklama", nargs="+", help="harcama açıklaması")
    komutlar.add_parser("listele", help="tüm harcamaları listeler")
    toplam_parser = komutlar.add_parser("toplam", help="bir ayın toplamını gösterir")
    toplam_parser.add_argument(
        "ay",
        nargs="?",
        default=None,
        help="YYYY-AA biçiminde ay, örn. 2024-03 (verilmezse bu ay)",
    )
    args = parser.parse_args()

    try:
        store = ExpenseStore(kayit_dosyasi())
        if args.komut == "ekle":
            aciklama = " ".join(args.aciklama)
            store.add(args.tutar, aciklama, bugun().isoformat())
            print("Harcama kaydedildi.")
        elif args.komut == "listele":
            _listele(store)
        else:
            _toplam(store, args.ay)
    except ValueError as hata:
        parser.error(str(hata))
    except OSError as hata:
        parser.error(f"kayıt dosyasına erişilemedi: {hata}")


if __name__ == "__main__":
    main()
