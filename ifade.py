'''Satır tabanlı hesap makinesi için ifade ayrıştırma ve sayı biçimleme.'''

from decimal import ROUND_HALF_UP, Context, Decimal
from math import isfinite
from typing import List, Mapping, Tuple, Union

Sayi = Union[int, float]
Belirtec = Tuple[str, Union[str, float]]

_RAKAMLAR = '0123456789'
_OPERATORLER = '+-*/()'


def ad_gecerli(ad: str) -> bool:
    '''Değişken adının kurallara uyup uymadığını döndürür.'''
    if not ad or not (ad[0] == '_' or ad[0].isalpha()):
        return False
    return all(c == '_' or c.isalnum() for c in ad)


def _belirtecle(metin: str) -> List[Belirtec]:
    belirtecler: List[Belirtec] = []
    i = 0
    n = len(metin)
    while i < n:
        c = metin[i]
        if c.isspace():
            i += 1
        elif c in _RAKAMLAR or c == '.':
            j = i
            while j < n and (metin[j] in _RAKAMLAR or metin[j] == '.'):
                j += 1
            parca = metin[i:j]
            if parca.count('.') > 1 or parca == '.':
                raise ValueError('geçersiz sayı: ' + parca)
            belirtecler.append(('SAYI', float(parca)))
            i = j
        elif c == '_' or c.isalpha():
            j = i + 1
            while j < n and (metin[j] == '_' or metin[j].isalnum()):
                j += 1
            belirtecler.append(('AD', metin[i:j]))
            i = j
        elif c in _OPERATORLER:
            belirtecler.append(('OP', c))
            i += 1
        else:
            raise ValueError('tanınmayan karakter: ' + c)
    return belirtecler


class _Ayristirici:
    def __init__(self, belirtecler: List[Belirtec], degiskenler: Mapping[str, Sayi]) -> None:
        self._belirtecler = belirtecler
        self._degiskenler = degiskenler
        self._konum = 0

    def ayristir(self) -> Sayi:
        if not self._belirtecler:
            raise ValueError('boş ifade')
        deger = self._toplama()
        if self._konum != len(self._belirtecler):
            raise ValueError('beklenmeyen belirteç')
        return deger

    def _operator_mi(self, *adaylar: str) -> bool:
        if self._konum >= len(self._belirtecler):
            return False
        tur, deger = self._belirtecler[self._konum]
        return tur == 'OP' and deger in adaylar

    def _toplama(self) -> Sayi:
        sol = self._carpma()
        while self._operator_mi('+', '-'):
            op = self._belirtecler[self._konum][1]
            self._konum += 1
            sag = self._carpma()
            sol = sol + sag if op == '+' else sol - sag
        return sol

    def _carpma(self) -> Sayi:
        sol = self._tekli()
        while self._operator_mi('*', '/'):
            op = self._belirtecler[self._konum][1]
            self._konum += 1
            sag = self._tekli()
            if op == '*':
                sol = sol * sag
            else:
                if sag == 0:
                    raise ZeroDivisionError('sıfıra bölme')
                sol = sol / sag
        return sol

    def _tekli(self) -> Sayi:
        eksi = False
        while self._operator_mi('-'):
            eksi = not eksi
            self._konum += 1
        deger = self._birincil()
        return -deger if eksi else deger

    def _birincil(self) -> Sayi:
        if self._konum >= len(self._belirtecler):
            raise ValueError('eksik operand')
        tur, deger = self._belirtecler[self._konum]
        self._konum += 1
        if tur == 'SAYI':
            return float(deger)
        if tur == 'AD':
            ad = str(deger)
            if ad not in self._degiskenler:
                raise KeyError(ad)
            return self._degiskenler[ad]
        if deger == '(':
            ic = self._toplama()
            if not self._operator_mi(')'):
                raise ValueError('eksik kapanış parantezi')
            self._konum += 1
            return ic
        raise ValueError('beklenmeyen belirteç: ' + str(deger))


def hesapla(metin: str, degiskenler: Mapping[str, Sayi]) -> Sayi:
    '''Metindeki aritmetik ifadeyi değişkenlerle birlikte hesaplar.'''
    return _Ayristirici(_belirtecle(metin), degiskenler).ayristir()


def bicimle(deger: Sayi, ondalik: int = 2) -> str:
    '''Sayıyı ondalik haneye sıfırdan uzaklaşarak yuvarlar ve gereksiz sıfırları atar.'''
    if isinstance(ondalik, bool) or not isinstance(ondalik, int) or not 0 <= ondalik <= 10:
        raise ValueError('ondalik 0-10 arasında tam sayı olmalı')
    if isinstance(deger, float) and not isfinite(deger):
        raise ValueError('sonlu olmayan sayı')
    sayi = Decimal(str(deger))
    kuantum = Decimal('1').scaleb(-ondalik)
    baglam = Context(prec=500)
    yuvarlanmis = sayi.quantize(kuantum, rounding=ROUND_HALF_UP, context=baglam)
    if yuvarlanmis == 0:
        return '0'
    metin = format(yuvarlanmis, 'f')
    if '.' in metin:
        metin = metin.rstrip('0').rstrip('.')
    return metin
