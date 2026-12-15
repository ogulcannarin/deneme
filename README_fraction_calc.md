# Kesirli Hesap Makinesi

`fraction_calc.py` tek dosyalı, yalnızca standart kütüphane kullanan bir modüldür.

## Kullanım

```python
from fraction_calc import evaluate

evaluate("1/3+1/6")  # Fraction(1, 2)
evaluate("(2+3)*4")  # Fraction(20, 1)
```

## Kurallar

- Desteklenen işlemler: tam sayılar, `+`, `-`, `*`, `/`, parantezler ve tekli eksi.
- `*` ve `/`, `+` ve `-`'den önce uygulanır; aynı öncelikteki işlemler soldan sağa değerlendirilir.
- Boşluklar yok sayılır.
- Sonuç her zaman `fractions.Fraction` türündedir; ondalık yuvarlama yapılmaz.
- Tekli artı (`+3`) desteklenmez.
- Ondalık sayılar (`1.5`) desteklenmez.

## Hatalar

- Sıfıra bölme: `ZeroDivisionError`.
- Boş ifade, dengesiz parantez, bilinmeyen karakter, eksik işlenen veya fazla token: `ValueError`.
- Aşırı derin iç içe yapılar (100 seviyenin üzerinde) `ValueError` ile reddedilir.

## Dilbilgisi

```
expr    := term (('+' | '-') term)*
term    := unary (('*' | '/') unary)*
unary   := '-' unary | primary
primary := INTEGER | '(' expr ')'
```
