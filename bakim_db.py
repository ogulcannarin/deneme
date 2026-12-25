import sqlite3
from typing import Any


class BakimDB:
    def __init__(self, yol: str) -> None:
        self._baglanti = sqlite3.connect(yol)
        self._tablolari_olustur()

    def _tablolari_olustur(self) -> None:
        with self._baglanti:
            self._baglanti.execute(
                'CREATE TABLE IF NOT EXISTS bakimlar ('
                'id INTEGER PRIMARY KEY, '
                'ad TEXT NOT NULL UNIQUE, '
                'aralik INTEGER NOT NULL CHECK (aralik > 0))'
            )
            self._baglanti.execute(
                'CREATE TABLE IF NOT EXISTS kayitlar ('
                'id INTEGER PRIMARY KEY, '
                'bakim_id INTEGER NOT NULL REFERENCES bakimlar (id), '
                'km INTEGER NOT NULL CHECK (km >= 0))'
            )

    def __enter__(self) -> 'BakimDB':
        return self

    def __exit__(self, tip: Any, deger: Any, izleme: Any) -> None:
        self.kapat()

    def kapat(self) -> None:
        self._baglanti.close()

    @staticmethod
    def _ad_dogrula(ad: Any) -> None:
        if not isinstance(ad, str) or ad == '':
            raise ValueError('bakım adı boş olamaz')

    @staticmethod
    def _tam_sayi_dogrula(deger: Any, alan: str) -> None:
        if isinstance(deger, bool) or not isinstance(deger, int):
            raise ValueError(f'{alan} tam sayı olmalı')

    def _bul(self, ad: str) -> Any:
        return self._baglanti.execute(
            'SELECT id, aralik FROM bakimlar WHERE ad = ?', (ad,)
        ).fetchone()

    def _son_km(self, bakim_id: int) -> Any:
        satir = self._baglanti.execute(
            'SELECT MAX(km) FROM kayitlar WHERE bakim_id = ?', (bakim_id,)
        ).fetchone()
        return satir[0]

    def ekle(self, ad: str, aralik: int) -> None:
        self._ad_dogrula(ad)
        self._tam_sayi_dogrula(aralik, 'aralik')
        if aralik <= 0:
            raise ValueError('aralık pozitif tam sayı olmalı')
        if self._bul(ad) is not None:
            raise ValueError(f'aynı adlı bakım zaten var: {ad}')
        try:
            with self._baglanti:
                self._baglanti.execute(
                    'INSERT INTO bakimlar (ad, aralik) VALUES (?, ?)', (ad, aralik)
                )
        except sqlite3.IntegrityError as hata:
            raise ValueError(f'aynı adlı bakım zaten var: {ad}') from hata

    def yapildi(self, ad: str, km: int) -> None:
        kayit = self._bul(ad)
        if kayit is None:
            raise KeyError(ad)
        self._tam_sayi_dogrula(km, 'km')
        if km < 0:
            raise ValueError('km 0 veya daha büyük olmalı')
        bakim_id = kayit[0]
        son = self._son_km(bakim_id)
        if son is not None and km < son:
            raise ValueError(f'km son kayıttan ({son}) küçük olamaz')
        with self._baglanti:
            self._baglanti.execute(
                'INSERT INTO kayitlar (bakim_id, km) VALUES (?, ?)', (bakim_id, km)
            )

    def durum(self, km: int) -> list[dict[str, Any]]:
        self._tam_sayi_dogrula(km, 'km')
        if km < 0:
            raise ValueError('km 0 veya daha büyük olmalı')
        satirlar: list[dict[str, Any]] = []
        bakimlar = self._baglanti.execute(
            'SELECT id, ad, aralik FROM bakimlar'
        ).fetchall()
        for bakim_id, ad, aralik in bakimlar:
            son = self._son_km(bakim_id)
            sonraki = aralik if son is None else son + aralik
            satirlar.append(
                {'ad': ad, 'son': son, 'sonraki': sonraki, 'kalan': sonraki - km}
            )
        satirlar.sort(key=lambda satir: (satir['kalan'], satir['ad']))
        return satirlar

    def gecmis(self, ad: str) -> list[int]:
        kayit = self._bul(ad)
        if kayit is None:
            raise KeyError(ad)
        satirlar = self._baglanti.execute(
            'SELECT km FROM kayitlar WHERE bakim_id = ? ORDER BY id', (kayit[0],)
        ).fetchall()
        return [satir[0] for satir in satirlar]
