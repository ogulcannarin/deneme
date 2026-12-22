import re
from fractions import Fraction

_TAM = re.compile(r'[0-9]+')
_ONDALIK = re.compile(r'[0-9]+\.[0-9]+')
_KESIR = re.compile(r'([0-9]+)/([0-9]+)')
_KARMA = re.compile(r'([0-9]+)\s+([0-9]+)/([0-9]+)')


def miktar_oku(metin: str) -> Fraction:
    if not isinstance(metin, str):
        raise ValueError(f'miktar yazı olmalı: {metin!r}')
    t = metin.strip()
    karma = _KARMA.fullmatch(t)
    kesir = _KESIR.fullmatch(t)
    if karma:
        tam = int(karma.group(1))
        pay = int(karma.group(2))
        payda = int(karma.group(3))
        if payda == 0:
            raise ValueError(f'payda sıfır olamaz: {metin!r}')
        deger = tam + Fraction(pay, payda)
    elif kesir:
        pay = int(kesir.group(1))
        payda = int(kesir.group(2))
        if payda == 0:
            raise ValueError(f'payda sıfır olamaz: {metin!r}')
        deger = Fraction(pay, payda)
    elif _ONDALIK.fullmatch(t):
        deger = Fraction(t)
    elif _TAM.fullmatch(t):
        deger = Fraction(int(t))
    else:
        raise ValueError(f'geçersiz miktar: {metin!r}')
    if deger <= 0:
        raise ValueError(f'miktar pozitif olmalı: {metin!r}')
    return deger


def miktar_yaz(f: Fraction) -> str:
    deger = Fraction(f)
    pay = deger.numerator
    payda = deger.denominator
    isaret = '-' if pay < 0 else ''
    if payda == 1:
        return f'{isaret}{abs(pay)}'
    tam, kalan = divmod(abs(pay), payda)
    if tam == 0:
        return f'{isaret}{kalan}/{payda}'
    return f'{isaret}{tam} {kalan}/{payda}'
