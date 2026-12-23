import sqlite3
from typing import Any, Optional

SQLITE_MIN_TAMSAYI = -(2 ** 63)
SQLITE_MAX_TAMSAYI = 2 ** 63 - 1


def _temizle(deger: Any, alan: str) -> str:
    """Değeri baş ve sondaki boşluklardan arındırır.

    Parametreler: deger (herhangi bir değer), alan (hata mesajında kullanılan alan adı).
    Dönüş: temizlenmiş metin. Boş kalırsa ValueError verir.
    """
    metin = str(deger).strip()
    if not metin:
        raise ValueError(f"{alan} boş olamaz")
    return metin


def _karsilastirma_bicimi(metin: Any) -> str:
    """Cevap karşılaştırması için metni boşluklardan arındırıp casefold yapar.

    Parametre: metin. Dönüş: karşılaştırmaya uygun küçük harfli metin.
    """
    return str(metin).strip().casefold()


class SoruDB:
    """SQLite tabanlı soru bankası."""

    def __init__(self, yol: str) -> None:
        """Veritabanını açar (yoksa oluşturur) ve tabloları hazırlar.

        Parametre: yol (veritabanı dosyasının yolu).
        """
        self.yol = yol
        self._baglanti = sqlite3.connect(yol)
        self._tablolari_olustur()

    def _tablolari_olustur(self) -> None:
        """Gerekli tabloları yoksa oluşturur."""
        with self._baglanti:
            self._baglanti.execute(
                "CREATE TABLE IF NOT EXISTS sorular ("
                "soru_no INTEGER PRIMARY KEY, "
                "konu TEXT NOT NULL, "
                "soru TEXT NOT NULL, "
                "cevap TEXT NOT NULL)"
            )
            self._baglanti.execute(
                "CREATE TABLE IF NOT EXISTS yanitlar ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "soru_no INTEGER NOT NULL, "
                "dogru INTEGER NOT NULL)"
            )

    def close(self) -> None:
        """Veritabanı bağlantısını kapatır."""
        self._baglanti.close()

    def ekle(self, konu: str, soru: str, cevap: str) -> int:
        """Yeni soru ekler ve sıra numarasını döndürür.

        Parametreler: konu, soru, cevap (baş/son boşluklar atılır).
        Dönüş: eklenen sorunun numarası (1'den başlar). Boş değer ValueError verir.
        """
        temiz_konu = _temizle(konu, "konu")
        temiz_soru = _temizle(soru, "soru")
        temiz_cevap = _temizle(cevap, "cevap")
        with self._baglanti:
            cursor = self._baglanti.execute(
                "INSERT INTO sorular (konu, soru, cevap) VALUES (?, ?, ?)",
                (temiz_konu, temiz_soru, temiz_cevap),
            )
            no = cursor.lastrowid
        return int(no)

    def cevap_getir(self, no: int) -> str:
        """Verilen soru numarasının doğru cevabını döndürür.

        Parametre: no (soru numarası). Dönüş: doğru cevap metni.
        Tam sayı değilse ya da SQLite tam sayı aralığı dışındaysa, veya soru yoksa KeyError verir.
        """
        if not isinstance(no, int):
            raise KeyError(no)
        if no < SQLITE_MIN_TAMSAYI or no > SQLITE_MAX_TAMSAYI:
            raise KeyError(no)
        satir = self._baglanti.execute(
            "SELECT cevap FROM sorular WHERE soru_no = ?", (no,)
        ).fetchone()
        if satir is None:
            raise KeyError(no)
        return str(satir[0])

    def yanitla(self, no: int, cevap: str) -> bool:
        """Verilen cevabı kaydeder ve doğru olup olmadığını döndürür.

        Parametreler: no (soru numarası), cevap (kullanıcı cevabı).
        Dönüş: doğruysa True, yanlışsa False. Olmayan soru KeyError verir.
        """
        dogru_cevap = self.cevap_getir(no)
        dogru = _karsilastirma_bicimi(cevap) == _karsilastirma_bicimi(dogru_cevap)
        with self._baglanti:
            self._baglanti.execute(
                "INSERT INTO yanitlar (soru_no, dogru) VALUES (?, ?)",
                (no, 1 if dogru else 0),
            )
        return bool(dogru)

    def siradaki(self, konu: Optional[str] = None) -> Optional[tuple[int, str, str]]:
        """Çalışılacak soruyu (no, konu, soru) olarak döndürür.

        Parametre: konu (verilirse yalnız o konudan seçilir, tam eşleşme).
        Dönüş: en az doğru yanıtlanmış, eşitlikte küçük numaralı soru; uygun soru yoksa None.
        """
        satir = self._baglanti.execute(
            "SELECT s.soru_no, s.konu, s.soru, "
            "(SELECT COUNT(*) FROM yanitlar y "
            "WHERE y.soru_no = s.soru_no AND y.dogru = 1) AS dogru_sayisi "
            "FROM sorular s "
            "WHERE (? IS NULL OR s.konu = ?) "
            "ORDER BY dogru_sayisi ASC, s.soru_no ASC "
            "LIMIT 1",
            (konu, konu),
        ).fetchone()
        if satir is None:
            return None
        return (int(satir[0]), str(satir[1]), str(satir[2]))

    def istatistik(self) -> list[tuple[str, int, int, int]]:
        """Her konu için (konu, soru_sayisi, dogru, yanlis) listesini döndürür.

        Dönüş: konu adına göre sıralı liste; veri yoksa boş liste.
        """
        sayilar: dict[str, list[int]] = {}
        for konu, adet in self._baglanti.execute(
            "SELECT konu, COUNT(*) FROM sorular GROUP BY konu"
        ).fetchall():
            sayilar[str(konu)] = [int(adet), 0, 0]
        for konu, dogru, adet in self._baglanti.execute(
            "SELECT s.konu, y.dogru, COUNT(*) FROM yanitlar y "
            "JOIN sorular s ON s.soru_no = y.soru_no "
            "GROUP BY s.konu, y.dogru"
        ).fetchall():
            kayit = sayilar.setdefault(str(konu), [0, 0, 0])
            if int(dogru) == 1:
                kayit[1] += int(adet)
            else:
                kayit[2] += int(adet)
        sonuc: list[tuple[str, int, int, int]] = []
        for konu in sorted(sayilar.keys()):
            soru_sayisi, dogru_sayisi, yanlis_sayisi = sayilar[konu]
            sonuc.append((konu, soru_sayisi, dogru_sayisi, yanlis_sayisi))
        return sonuc
