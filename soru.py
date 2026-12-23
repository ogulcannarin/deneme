import argparse
import sqlite3

from soru_db import SoruDB

VERITABANI_DOSYASI = "sorular.db"


def sayi_no(metin: str) -> int:
    """Metni soru numarasına (tam sayıya) çevirir.

    Parametre: metin (komut satırındaki numara). Dönüş: tam sayı.
    Tam sayı değilse argparse.ArgumentTypeError verir.
    """
    try:
        return int(metin)
    except ValueError:
        raise argparse.ArgumentTypeError("soru numarası bir tam sayı olmalı")


def parser_olustur() -> argparse.ArgumentParser:
    """Komut satırı ayrıştırıcısını oluşturur.

    Dönüş: ekle, sor, yanitla ve istatistik alt komutlarını içeren ArgumentParser.
    """
    parser = argparse.ArgumentParser(prog="soru.py", description="Sınav soru bankası")
    altkomutlar = parser.add_subparsers(dest="komut")

    ekle = altkomutlar.add_parser("ekle", help="yeni soru ekle")
    ekle.add_argument("konu")
    ekle.add_argument("soru")
    ekle.add_argument("cevap")

    sor = altkomutlar.add_parser("sor", help="sıradaki soruyu göster")
    sor.add_argument("--konu", default=None)

    yanitla = altkomutlar.add_parser("yanitla", help="soruyu yanıtla")
    yanitla.add_argument("no", type=sayi_no)
    yanitla.add_argument("cevap")

    altkomutlar.add_parser("istatistik", help="konu istatistikleri")
    return parser


def komut_calistir(db: SoruDB, args: argparse.Namespace, parser: argparse.ArgumentParser) -> list[str]:
    """Komutu çalıştırır ve yazdırılacak satırları döndürür.

    Parametreler: db (soru veritabanı), args (ayrıştırılmış argümanlar), parser (hata bildirimi için).
    Dönüş: çıktı satırlarının listesi. Hatalarda parser.error ile çıkış kodu 2 kullanılır.
    """
    try:
        if args.komut == "ekle":
            no = db.ekle(args.konu, args.soru, args.cevap)
            return [f"eklendi: {no}"]
        if args.komut == "sor":
            kayit = db.siradaki(args.konu)
            if kayit is None:
                return ["Soru yok."]
            no, konu, soru = kayit
            return [f"{no}. [{konu}] {soru}"]
        if args.komut == "yanitla":
            dogru_cevap = db.cevap_getir(args.no)
            if db.yanitla(args.no, args.cevap):
                return ["doğru"]
            return [f"yanlış, cevap: {dogru_cevap}"]
        if args.komut == "istatistik":
            satirlar = db.istatistik()
            if not satirlar:
                return ["Soru yok."]
            cikti: list[str] = []
            for konu, soru_sayisi, dogru, yanlis in satirlar:
                cikti.append(f"{konu}: {soru_sayisi} soru, {dogru} doğru, {yanlis} yanlış")
            return cikti
    except ValueError as exc:
        parser.error(str(exc))
    except (KeyError, OverflowError):
        parser.error("soru bulunamadı")
    except sqlite3.Error as exc:
        parser.error(f"veritabanı hatası: {exc}")
    parser.error("bilinmeyen komut")
    return []


def main() -> None:
    """Programın giriş noktası: argümanları okur, komutu çalıştırır ve çıktıyı yazar."""
    parser = parser_olustur()
    args = parser.parse_args()
    if args.komut is None:
        parser.error("komut verilmedi (ekle, sor, yanitla, istatistik)")
    try:
        db = SoruDB(VERITABANI_DOSYASI)
    except sqlite3.Error as exc:
        parser.error(f"veritabanı açılamadı: {exc}")
    try:
        satirlar = komut_calistir(db, args, parser)
    finally:
        db.close()
    for satir in satirlar:
        print(satir)


if __name__ == "__main__":
    main()
