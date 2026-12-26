"""Komut satırı harcama takip programı: ekle, listele ve toplam komutları."""
import argparse
import datetime
import os
from decimal import Decimal

from expense_store import ExpenseStore

VARSAYILAN_DOSYA = "harcamalar.txt"


def kayit_dosyasi() -> str:
    return os.environ.get("EXPENSE_FILE", VARSAYILAN_DOSYA)


def bugun() -> datetime.date:
    return datetime.date.today()


def _listele(store: ExpenseStore) -> None:
    kayitlar = store.entries()
    if not kayitlar:
        print("Henüz harcama yok.")
        return
    for tarih, tutar, aciklama in kayitlar:
        print(f"{tarih} {tutar} {aciklama}")


def _toplam(store: ExpenseStore) -> None:
    simdi = bugun()
    toplam = store.month_total(simdi.year, simdi.month).quantize(Decimal("0.01"))
    metin = str(toplam).replace(".", ",")
    print(f"Bu ayın toplamı: {metin}")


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
    komutlar.add_parser("toplam", help="bu ayın toplamını gösterir")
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
            _toplam(store)
    except ValueError as hata:
        parser.error(str(hata))
    except OSError as hata:
        parser.error(f"kayıt dosyasına erişilemedi: {hata}")


if __name__ == "__main__":
    main()
