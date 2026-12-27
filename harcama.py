"""Komut satırı harcama takip programı: ekle, taksit, listele, toplam ve en-buyuk komutları."""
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


def _taksit_sayisi(metin: str) -> int:
    try:
        return int(metin)
    except ValueError as hata:
        raise ValueError(f"Taksit sayısı tam sayı olmalı: {metin!r}") from hata


def _taksit(store: ExpenseStore, tutar: str, sayi: str, aciklama: str) -> None:
    adet = _taksit_sayisi(sayi)
    store.add_installments(tutar, aciklama, bugun().isoformat(), adet)
    print("Taksitli harcama kaydedildi.")


def _en_buyuk(store: ExpenseStore, ay: str, sayi: str) -> None:
    yil, ay_no = _ay_coz(ay)
    try:
        adet = int(sayi)
    except ValueError as hata:
        raise ValueError(f"Harcama sayısı tam sayı olmalı: {sayi!r}") from hata
    kayitlar = store.largest(yil, ay_no, adet)
    if not kayitlar:
        print(f"{ay} ayında harcama yok.")
        return
    for tarih, tutar, aciklama in kayitlar:
        print(f"{tarih} {tutar} {aciklama}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="harcama.py",
        description="Harcamalarınızı kaydedin ve ay sonu toplamını görün.",
    )
    komutlar = parser.add_subparsers(dest="komut", metavar="komut", required=True)
    ekle = komutlar.add_parser("ekle", help="yeni harcama ekler")
    ekle.add_argument("tutar", help="örn. 12,50")
    ekle.add_argument("aciklama", nargs="+", help="harcama açıklaması")
    taksit = komutlar.add_parser(
        "taksit", help="tutarı taksitlere bölerek her aya ayrı harcama ekler"
    )
    taksit.add_argument("tutar", help="örn. 100,00")
    taksit.add_argument("taksit_sayisi", help="taksit sayısı, örn. 3")
    taksit.add_argument("aciklama", nargs="+", help="harcama açıklaması")
    komutlar.add_parser("listele", help="tüm harcamaları listeler")
    toplam_parser = komutlar.add_parser("toplam", help="bir ayın toplamını gösterir")
    toplam_parser.add_argument(
        "ay",
        nargs="?",
        default=None,
        help="YYYY-AA biçiminde ay, örn. 2024-03 (verilmezse bu ay)",
    )
    en_buyuk = komutlar.add_parser(
        "en-buyuk", help="bir ayın en büyük harcamalarını gösterir"
    )
    en_buyuk.add_argument("ay", help="YYYY-AA biçiminde ay, örn. 2024-03")
    en_buyuk.add_argument("sayi", help="gösterilecek harcama sayısı, örn. 3")
    args = parser.parse_args()

    try:
        store = ExpenseStore(kayit_dosyasi())
        if args.komut == "ekle":
            aciklama = " ".join(args.aciklama)
            store.add(args.tutar, aciklama, bugun().isoformat())
            print("Harcama kaydedildi.")
        elif args.komut == "taksit":
            aciklama = " ".join(args.aciklama)
            _taksit(store, args.tutar, args.taksit_sayisi, aciklama)
        elif args.komut == "listele":
            _listele(store)
        elif args.komut == "en-buyuk":
            _en_buyuk(store, args.ay, args.sayi)
        else:
            _toplam(store, args.ay)
    except ValueError as hata:
        parser.error(str(hata))
    except OSError as hata:
        parser.error(f"kayıt dosyasına erişilemedi: {hata}")


if __name__ == "__main__":
    main()
