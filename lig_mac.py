import re

_MAC_DESENI = re.compile(
    r"^\s*(?P<ev>\S.*?)\s+(?P<evg>[0-9]+)\s*-\s*(?P<depg>[0-9]+)\s+(?P<dep>\S.*?)\s*$"
)


def mac_coz(satir: str) -> tuple[str, int, int, str]:
    if not isinstance(satir, str):
        raise ValueError("Maç satırı metin olmalıdır")
    eslesme = _MAC_DESENI.match(satir)
    if eslesme is None:
        raise ValueError("Geçersiz maç satırı biçimi: 'Ev 2-1 Deplasman' bekleniyor")
    ev_takim: str = eslesme.group("ev").strip()
    dep_takim: str = eslesme.group("dep").strip()
    if not ev_takim or not dep_takim:
        raise ValueError("Takım adı boş olamaz")
    if ev_takim == dep_takim:
        raise ValueError("Takım kendisiyle oynayamaz")
    ev_gol: int = int(eslesme.group("evg"))
    dep_gol: int = int(eslesme.group("depg"))
    return (ev_takim, ev_gol, dep_gol, dep_takim)
