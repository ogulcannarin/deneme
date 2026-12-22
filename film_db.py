import sqlite3
from typing import Any, Optional

MIN_YIL = 1888
MAX_YIL = 2100
MIN_PUAN = 1
MAX_PUAN = 10

Kayit = tuple[str, int, Optional[float], int]


def _ad_kontrol(ad: Any) -> str:
    if not isinstance(ad, str):
        raise ValueError('film adı metin olmalıdır')
    temiz = ad.strip()
    if not temiz:
        raise ValueError('film adı boş olamaz')
    return temiz


def _yil_kontrol(yil: Any) -> int:
    if isinstance(yil, bool) or not isinstance(yil, int):
        raise ValueError('yıl tam sayı olmalıdır')
    if yil < MIN_YIL or yil > MAX_YIL:
        raise ValueError(f'yıl {MIN_YIL} ile {MAX_YIL} arasında olmalıdır')
    return yil


def _puan_kontrol(puan: Any) -> int:
    if isinstance(puan, bool) or not isinstance(puan, int):
        raise ValueError('puan tam sayı olmalıdır')
    if puan < MIN_PUAN or puan > MAX_PUAN:
        raise ValueError(f'puan {MIN_PUAN} ile {MAX_PUAN} arasında olmalıdır')
    return puan


class FilmDB:
    def __init__(self, yol: str) -> None:
        self._conn = sqlite3.connect(yol)
        with self._conn:
            self._conn.execute(
                'CREATE TABLE IF NOT EXISTS films ('
                'id INTEGER PRIMARY KEY, '
                'ad TEXT NOT NULL, '
                'norm_ad TEXT NOT NULL, '
                'yil INTEGER NOT NULL, '
                'UNIQUE (norm_ad, yil))'
            )
            self._conn.execute(
                'CREATE TABLE IF NOT EXISTS puanlar ('
                'id INTEGER PRIMARY KEY, '
                'film_id INTEGER NOT NULL REFERENCES films(id), '
                'puan INTEGER NOT NULL CHECK (puan BETWEEN 1 AND 10))'
            )

    def close(self) -> None:
        self._conn.close()

    def _bul(self, ad: Any, yil: Any) -> tuple[int, str]:
        if not isinstance(ad, str) or isinstance(yil, bool) or not isinstance(yil, int):
            raise KeyError('film bulunamadı')
        temiz = ad.strip()
        satir = self._conn.execute(
            'SELECT id, ad FROM films WHERE norm_ad = ? AND yil = ?',
            (temiz.lower(), yil),
        ).fetchone()
        if satir is None:
            raise KeyError('film bulunamadı')
        return int(satir[0]), str(satir[1])

    def _ortalama_id(self, film_id: int) -> Optional[float]:
        satir = self._conn.execute(
            'SELECT COUNT(*), COALESCE(SUM(puan), 0) FROM puanlar WHERE film_id = ?',
            (film_id,),
        ).fetchone()
        sayi = int(satir[0])
        toplam = int(satir[1])
        if sayi == 0:
            return None
        return toplam / sayi

    def ekle(self, ad: Any, yil: Any) -> None:
        temiz = _ad_kontrol(ad)
        yil_temiz = _yil_kontrol(yil)
        norm = temiz.lower()
        with self._conn:
            var = self._conn.execute(
                'SELECT 1 FROM films WHERE norm_ad = ? AND yil = ?',
                (norm, yil_temiz),
            ).fetchone()
            if var is not None:
                raise ValueError('bu film zaten var')
            self._conn.execute(
                'INSERT INTO films (ad, norm_ad, yil) VALUES (?, ?, ?)',
                (temiz, norm, yil_temiz),
            )

    def puanla(self, ad: Any, yil: Any, puan: Any) -> tuple[str, Optional[float]]:
        puan_temiz = _puan_kontrol(puan)
        film_id, goruntu = self._bul(ad, yil)
        with self._conn:
            self._conn.execute(
                'INSERT INTO puanlar (film_id, puan) VALUES (?, ?)',
                (film_id, puan_temiz),
            )
        return goruntu, self._ortalama_id(film_id)

    def ortalama(self, ad: Any, yil: Any) -> Optional[float]:
        film_id, _ = self._bul(ad, yil)
        return self._ortalama_id(film_id)

    def liste(self) -> list[Kayit]:
        satirlar = self._conn.execute(
            'SELECT f.ad, f.yil, COUNT(p.id), COALESCE(SUM(p.puan), 0) '
            'FROM films f LEFT JOIN puanlar p ON p.film_id = f.id '
            'GROUP BY f.id'
        ).fetchall()
        kayitlar: list[Kayit] = []
        for satir in satirlar:
            ad = str(satir[0])
            yil = int(satir[1])
            sayi = int(satir[2])
            toplam = int(satir[3])
            ort: Optional[float] = toplam / sayi if sayi else None
            kayitlar.append((ad, yil, ort, sayi))

        def anahtar(kayit: Kayit) -> tuple[int, float, str, int]:
            ad_k, yil_k, ort_k, _ = kayit
            if ort_k is None:
                return (1, 0.0, ad_k.lower(), yil_k)
            return (0, -ort_k, ad_k.lower(), yil_k)

        kayitlar.sort(key=anahtar)
        return kayitlar

    def sil(self, ad: Any, yil: Any) -> str:
        film_id, goruntu = self._bul(ad, yil)
        with self._conn:
            self._conn.execute('DELETE FROM puanlar WHERE film_id = ?', (film_id,))
            self._conn.execute('DELETE FROM films WHERE id = ?', (film_id,))
        return goruntu
