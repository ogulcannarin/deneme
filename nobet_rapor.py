from datetime import date
from typing import Optional, Sequence, Union

GUN_KISALTMALARI: tuple[str, ...] = ('Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt', 'Paz')


def _ad_al(kisi: object) -> str:
    if isinstance(kisi, str):
        return kisi
    ad = getattr(kisi, 'ad')
    return ad


def ozet(
    plan: Sequence[tuple[date, Optional[str]]],
    kisiler: Sequence[Union[str, object]],
) -> list[tuple[str, int, int]]:
    adlar = [_ad_al(k) for k in kisiler]
    toplam: dict[str, int] = {ad: 0 for ad in adlar}
    hafta_sonu: dict[str, int] = {ad: 0 for ad in adlar}
    for gun, ad in plan:
        if ad is None or ad not in toplam:
            continue
        toplam[ad] += 1
        if gun.weekday() >= 5:
            hafta_sonu[ad] += 1
    return [(ad, toplam[ad], hafta_sonu[ad]) for ad in adlar]


def metin(plan: Sequence[tuple[date, Optional[str]]]) -> str:
    satirlar: list[str] = []
    for gun, ad in plan:
        gun_adi = GUN_KISALTMALARI[gun.weekday()]
        gosterim = '---' if ad is None else ad
        satirlar.append(f'{gun.isoformat()} {gun_adi} {gosterim}')
    return '\n'.join(satirlar)
