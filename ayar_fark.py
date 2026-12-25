import argparse
from typing import Mapping

from ayar_oku import HataliSatir, karsilastir, oku


def _yukle(yol: str) -> dict[str, str]:
    with open(yol, encoding="utf-8") as dosya:
        metin = dosya.read()
    return oku(metin)


def _fark_satirlari(
    eski: Mapping[str, str], yeni: Mapping[str, str]
) -> list[tuple[str, str]]:
    fark = karsilastir(eski, yeni)
    satirlar: list[tuple[str, str]] = []
    for ad in fark["eklenen"]:
        satirlar.append((ad, f"+ {ad} = {yeni[ad]}"))
    for ad in fark["silinen"]:
        satirlar.append((ad, f"- {ad} = {eski[ad]}"))
    for ad in fark["degisen"]:
        satirlar.append((ad, f"~ {ad}: {eski[ad]} -> {yeni[ad]}"))
    satirlar.sort(key=lambda parca: parca[0])
    return satirlar


def main() -> None:
    parser = argparse.ArgumentParser(description="İki ayar dosyasını karşılaştırır.")
    parser.add_argument("eski", help="eski ayar dosyası")
    parser.add_argument("yeni", help="yeni ayar dosyası")
    parser.add_argument(
        "--ozet", action="store_true", help="yalnız sayıları göster"
    )
    args = parser.parse_args()

    try:
        eski = _yukle(args.eski)
    except FileNotFoundError:
        print(f"dosya bulunamadı: {args.eski}")
        parser.exit(2)
    except HataliSatir as hata:
        print(f"{args.eski}: hatalı satır {hata.satir}")
        parser.exit(2)

    try:
        yeni = _yukle(args.yeni)
    except FileNotFoundError:
        print(f"dosya bulunamadı: {args.yeni}")
        parser.exit(2)
    except HataliSatir as hata:
        print(f"{args.yeni}: hatalı satır {hata.satir}")
        parser.exit(2)

    fark = karsilastir(eski, yeni)
    if not fark["eklenen"] and not fark["silinen"] and not fark["degisen"]:
        print("fark yok")
        return

    if args.ozet:
        print(
            f"eklenen: {len(fark['eklenen'])}, "
            f"silinen: {len(fark['silinen'])}, "
            f"değişen: {len(fark['degisen'])}"
        )
        return

    for _, satir in _fark_satirlari(eski, yeni):
        print(satir)


if __name__ == "__main__":
    main()
