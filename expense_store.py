"""Harcama kayıtlarını UTF-8 bir dosyada saklar ve aylık toplamını hesaplar."""
import calendar
import datetime
import json
import os
import re
from decimal import Decimal

_TUTAR_DESENI = re.compile(r"(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)(?:,[0-9]+)?")
_TARIH_DESENI = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _tutari_dogrula(tutar: str) -> None:
    if not isinstance(tutar, str) or _TUTAR_DESENI.fullmatch(tutar) is None:
        raise ValueError(
            f"Tutar 12,50, 120 veya 1.250,00 biçiminde olmalı: {tutar!r}"
        )


def _tarihi_dogrula(tarih: str) -> datetime.date:
    if not isinstance(tarih, str) or _TARIH_DESENI.fullmatch(tarih) is None:
        raise ValueError(f"Tarih YYYY-AA-GG biçiminde olmalı: {tarih!r}")
    try:
        return datetime.date.fromisoformat(tarih)
    except ValueError as hata:
        raise ValueError(f"Geçersiz tarih: {tarih!r}") from hata


def _tutari_coz(tutar: str) -> Decimal:
    """Türkçe biçimdeki tutar metnini (1.250,00) Decimal'e çevirir."""
    normal = tutar.replace(".", "").replace(",", ".")
    return Decimal(normal)


def _kayit_satiri(tarih: str, tutar: str, aciklama: str) -> str:
    return json.dumps(
        {"tarih": tarih, "tutar": tutar, "aciklama": aciklama},
        ensure_ascii=False,
    )


def _kurustan_metne(kurus: int) -> str:
    """Kuruş cinsinden tam sayıyı Türkçe tutar metnine (1.250,00) çevirir."""
    tam, kalan = divmod(kurus, 100)
    return f"{tam:,}".replace(",", ".") + f",{kalan:02d}"


def _ay_ilerlet(gun: datetime.date, adim: int) -> datetime.date:
    """Günü aynı tutarak adim ay ileri alır; gün kısa ayda ayın son gününe sabitlenir."""
    toplam_ay = gun.month - 1 + adim
    yil = gun.year + toplam_ay // 12
    ay = toplam_ay % 12 + 1
    son_gun = calendar.monthrange(yil, ay)[1]
    return datetime.date(yil, ay, min(gun.day, son_gun))


class ExpenseStore:
    def __init__(self, path: str) -> None:
        self._path = path
        self._kayitlar: list[tuple[str, str, str]] = []
        self._yukle()

    def _yukle(self) -> None:
        if not os.path.exists(self._path):
            return
        with open(self._path, "r", encoding="utf-8") as dosya:
            metin = dosya.read()
        for satir in metin.split("\n"):
            if not satir.strip():
                continue
            try:
                veri = json.loads(satir)
                tarih = veri["tarih"]
                tutar = veri["tutar"]
                aciklama = veri["aciklama"]
            except (ValueError, KeyError, TypeError) as hata:
                raise ValueError(f"Kayıt dosyası bozuk: {self._path}") from hata
            _tarihi_dogrula(tarih)
            _tutari_dogrula(tutar)
            if not isinstance(aciklama, str):
                raise ValueError(f"Kayıt dosyası bozuk: {self._path}")
            self._kayitlar.append((tarih, tutar, aciklama))

    def _dosyaya_yaz(self, kayitlar: list[tuple[str, str, str]]) -> None:
        metin = "".join(_kayit_satiri(*kayit) + "\n" for kayit in kayitlar)
        with open(self._path, "a", encoding="utf-8") as dosya:
            dosya.write(metin)

    def add(self, amount: str, description: str, date: str) -> None:
        """Harcamayı doğrular, dosyaya ekler ve bellekteki listeye alır."""
        _tutari_dogrula(amount)
        _tarihi_dogrula(date)
        if not isinstance(description, str):
            raise ValueError("Açıklama metin olmalı.")
        self._dosyaya_yaz([(date, amount, description)])
        self._kayitlar.append((date, amount, description))

    def add_installments(
        self, amount: str, description: str, date: str, count: int
    ) -> None:
        """Tutarı count taksite böler; her taksit kendi ayına ayrı bir kayıt olarak eklenir.

        Kuruş farkı son taksite yazılır, böylece taksitlerin toplamı tutara tam eşittir.
        Tüm kayıtlar yazılmadan önce doğrulanır; hata durumunda dosyaya hiçbir şey yazılmaz.
        """
        _tutari_dogrula(amount)
        baslangic = _tarihi_dogrula(date)
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ValueError(
                f"Taksit sayısı 1 veya daha büyük tam sayı olmalı: {count!r}"
            )
        if not isinstance(description, str):
            raise ValueError("Açıklama metin olmalı.")
        kurus_ondalik = _tutari_coz(amount) * 100
        if kurus_ondalik != kurus_ondalik.to_integral_value():
            raise ValueError(
                f"Tutar taksitlere bölünecek kadar kuruşa tam olmalı: {amount!r}"
            )
        toplam_kurus = int(kurus_ondalik)
        temel, artan = divmod(toplam_kurus, count)
        kayitlar: list[tuple[str, str, str]] = []
        for adim in range(count):
            kurus = temel + artan if adim == count - 1 else temel
            taksit_tarihi = _ay_ilerlet(baslangic, adim).isoformat()
            kayitlar.append((taksit_tarihi, _kurustan_metne(kurus), description))
        self._dosyaya_yaz(kayitlar)
        self._kayitlar.extend(kayitlar)

    def entries(self) -> list[tuple[str, str, str]]:
        """Harcamaları eklenme sırasıyla (tarih, tutar metni, açıklama) olarak döner."""
        return list(self._kayitlar)

    def month_total(self, year: int, month: int) -> Decimal:
        """Verilen takvim ayına düşen harcamaların Decimal toplamını döner."""
        toplam = Decimal("0")
        for tarih, tutar, _ in self._kayitlar:
            gun = datetime.date.fromisoformat(tarih)
            if gun.year == year and gun.month == month:
                toplam += _tutari_coz(tutar)
        return toplam

    def largest(self, year: int, month: int, count: int) -> list[tuple[str, str, str]]:
        """Verilen ayın en büyük `count` harcamasını tutara göre azalan sırada döner.

        Tutarlar sayısal olarak karşılaştırılır; döndürülen tutar metni aynen korunur.
        Ayda `count` kadar harcama yoksa o aydaki tüm harcamalar döner.
        """
        adaylar: list[tuple[str, str, str]] = []
        for kayit in self._kayitlar:
            gun = datetime.date.fromisoformat(kayit[0])
            if gun.year == year and gun.month == month:
                adaylar.append(kayit)
        adaylar.sort(key=lambda kayit: _tutari_coz(kayit[1]), reverse=True)
        if count <= 0:
            return []
        return adaylar[:count]
