'''Kelime avı ızgarası: eşit uzunlukta harf satırlarından oluşan veri yapısı.'''

from typing import Sequence


class Izgara:
    '''Eşit uzunlukta, boş olmayan satırlardan oluşan harf ızgarası.'''

    def __init__(self, satirlar: Sequence[str]) -> None:
        if isinstance(satirlar, str) or not isinstance(satirlar, (list, tuple)):
            raise ValueError('satirlar bir liste olmalıdır')
        if len(satirlar) == 0:
            raise ValueError('ızgara en az bir satır içermelidir')
        for satir in satirlar:
            if not isinstance(satir, str) or satir == '':
                raise ValueError('her satır boş olmayan bir metin olmalıdır')
        sutun_sayisi = len(satirlar[0])
        for satir in satirlar:
            if len(satir) != sutun_sayisi:
                raise ValueError('bütün satırların uzunluğu aynı olmalıdır')
        self._satirlar: tuple[str, ...] = tuple(satirlar)
        self.satir_sayisi: int = len(self._satirlar)
        self.sutun_sayisi: int = sutun_sayisi

    def icinde(self, satir: int, sutun: int) -> bool:
        '''Verilen konum ızgaranın içindeyse True döndürür.'''
        return 0 <= satir < self.satir_sayisi and 0 <= sutun < self.sutun_sayisi

    def harf(self, satir: int, sutun: int) -> str:
        '''0 tabanlı konumdaki harfi döndürür; dışarıdaysa IndexError fırlatır.'''
        if not self.icinde(satir, sutun):
            raise IndexError(f'({satir}, {sutun}) konumu ızgaranın dışında')
        return self._satirlar[satir][sutun]
