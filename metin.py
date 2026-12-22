import argparse

from metin_say import en_cok, kelimeler


def _pozitif_tam(deger: str) -> int:
    """Parse a command-line value as a positive integer.

    Raises argparse.ArgumentTypeError when the value is not an integer or is
    not greater than zero, so argparse reports it and exits with code 2.
    """
    try:
        sayi = int(deger)
    except ValueError:
        raise argparse.ArgumentTypeError("N pozitif bir tam sayı olmalı: " + deger)
    if sayi <= 0:
        raise argparse.ArgumentTypeError("N pozitif bir tam sayı olmalı: " + deger)
    return sayi


def _haric_listesi(deger: str) -> list[str]:
    """Split a comma-separated list of words, dropping empty entries.

    Returns the stripped words in the order given.
    """
    return [parca.strip() for parca in deger.split(",") if parca.strip()]


def _dosya_hatasi(parser: argparse.ArgumentParser, mesaj: str) -> None:
    """Show a file error on stdout and end the program with exit code 2.

    The message is printed as ordinary output, then parser.error ends the
    program with code 2 without a traceback.
    """
    print(mesaj)
    parser.error(mesaj)


def main(argv: list[str] | None = None) -> int:
    """Run the word counter from the command line.

    Reads the given UTF-8 file, prints the line, word and distinct-word counts,
    then lists the most frequent words. Exits with code 2 on a missing file,
    an unreadable file or an invalid N. Returns 0 on success.
    """
    parser = argparse.ArgumentParser(
        prog="metin.py",
        description="Bir metin dosyasındaki kelimeleri sayar.",
    )
    parser.add_argument("dosya", help="UTF-8 metin dosyasının yolu")
    parser.add_argument(
        "--en-cok",
        type=_pozitif_tam,
        default=5,
        dest="en_cok_sayisi",
        help="listelenecek en çok geçen kelime sayısı (varsayılan 5)",
    )
    parser.add_argument(
        "--haric",
        type=_haric_listesi,
        default=[],
        help="listede gösterilmeyecek kelimeler, virgülle ayrılmış",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.dosya, encoding="utf-8") as dosya:
            metin = dosya.read()
    except FileNotFoundError:
        _dosya_hatasi(parser, "dosya bulunamadı: " + args.dosya)
        return 2
    except UnicodeDecodeError:
        _dosya_hatasi(parser, "dosya UTF-8 kodlamalı değil: " + args.dosya)
        return 2
    except OSError:
        _dosya_hatasi(parser, "dosya okunamadı: " + args.dosya)
        return 2

    satir_sayisi = len(metin.splitlines())
    sozcukler = kelimeler(metin)
    print("satır: " + str(satir_sayisi))
    print("kelime: " + str(len(sozcukler)))
    print("farklı: " + str(len(set(sozcukler))))
    for kelime, adet in en_cok(metin, args.en_cok_sayisi, args.haric):
        print(kelime + " " + str(adet))
    return 0


if __name__ == "__main__":
    main()
