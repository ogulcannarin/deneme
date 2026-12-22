"""AVM otopark ücret hesaplama modülü. Tüm tutarlar kuruş cinsindendir."""

import re
from datetime import datetime
from typing import Final

_TIMESTAMP_RE: Final = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}")
_TIMESTAMP_FORMAT: Final[str] = "%Y-%m-%d %H:%M"

FREE_MINUTES: Final[int] = 15
NIGHT_FEE: Final[int] = 3000
NIGHT_LAST_MINUTE_OF_DAY: Final[int] = 7 * 60
SLICE_MINUTES: Final[int] = 24 * 60
MINUTES_PER_HOUR: Final[int] = 60

# araç türü: (taban ücret, sonraki her saat, günlük tavan)
RATES: Final[dict[str, tuple[int, int, int]]] = {
    "car": (4000, 2500, 15000),
    "motorcycle": (2000, 1000, 6000),
    "van": (6000, 4000, 25000),
}


def _parse_timestamp(value: str, name: str) -> datetime:
    """'YYYY-MM-DD HH:MM' metnini katı biçimde doğrular ve datetime'a çevirir.

    Parametreler:
        value: Ayrıştırılacak metin.
        name: Hata mesajlarında kullanılacak alan adı (ör. "entry").

    Dönüş: Geçerli bir tarih/saat için datetime nesnesi.

    Hata: Biçim tam eşleşmiyorsa ya da tarih/saat mevcut değilse ValueError.
    """
    if not isinstance(value, str) or _TIMESTAMP_RE.fullmatch(value) is None:
        raise ValueError(f"{name} 'YYYY-MM-DD HH:MM' biçiminde olmalıdır: {value!r}")
    try:
        return datetime.strptime(value, _TIMESTAMP_FORMAT)
    except ValueError as exc:
        raise ValueError(f"{name} geçerli bir tarih/saat değil: {value!r}") from exc


def _slice_fee(minutes: int, base: int, hourly: int, cap: int) -> int:
    """Bir dilimin ücreti: başlamış saatler üzerinden, günlük tavanla sınırlı."""
    started_hours = -(-minutes // MINUTES_PER_HOUR)
    fee_value = base + (started_hours - 1) * hourly
    return min(fee_value, cap)


def fee(entry: str, exit_text: str, vehicle: str = "car") -> int:
    """Otopark ücretini kuruş cinsinden döndürür.

    entry: giriş zamanı ('YYYY-MM-DD HH:MM').
    exit_text: çıkış zamanı ('YYYY-MM-DD HH:MM'); parametre sırası korunmuştur.
    vehicle: "car", "motorcycle" ya da "van".
    """
    entry_dt = _parse_timestamp(entry, "entry")
    exit_dt = _parse_timestamp(exit_text, "exit")

    if not isinstance(vehicle, str) or vehicle not in RATES:
        raise ValueError(f"Desteklenmeyen araç türü: {vehicle!r}")
    base, hourly, cap = RATES[vehicle]

    if exit_dt < entry_dt:
        raise ValueError("Çıkış zamanı giriş zamanından önce olamaz.")

    delta = exit_dt - entry_dt
    total_minutes = delta.days * SLICE_MINUTES + delta.seconds // 60

    # Ücretsizlik kuralı gece tarifesinden önce değerlendirilir.
    if total_minutes <= FREE_MINUTES:
        return 0

    exit_minute_of_day = exit_dt.hour * MINUTES_PER_HOUR + exit_dt.minute
    same_day = entry_dt.date() == exit_dt.date()
    if same_day and exit_minute_of_day <= NIGHT_LAST_MINUTE_OF_DAY:
        return NIGHT_FEE

    total = 0
    remaining = total_minutes
    while remaining > 0:
        chunk = min(remaining, SLICE_MINUTES)
        total += _slice_fee(chunk, base, hourly, cap)
        remaining -= chunk
    return int(total)
