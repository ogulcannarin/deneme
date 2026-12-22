# fraction_calc

Tek dosyalı, yalnızca standart kütüphaneyi kullanan kesirli hesap makinesi modülüdür.

## Kullanım

```python
from fraction_calc import evaluate

evaluate('1/3+1/3+1/3')  # Fraction(1, 1)
evaluate('2+3*4')        # Fraction(14, 1)
evaluate('-(2+1)')       # Fraction(-3, 1)
```

## Davranış

- Tam sayılar, `+ - * /`, parantezler ve tekli eksi desteklenir.
- `*` ve `/` önceliklidir; aynı öncelikteki işlemler soldan sağa değerlendirilir.
- Boşluklar işlemler arasında ayırıcı olarak yok sayılır.
- Sonuç her zaman `fractions.Fraction` türündedir; ondalık yuvarlama yapılmaz.
- Sıfıra bölme `ZeroDivisionError` fırlatır.
- Boş ifade, dengesiz parantez, desteklenmeyen karakter veya eksik işlenen `ValueError` fırlatır.
- `eval`, `exec` veya benzeri dinamik çalıştırma kullanılmaz.

## Kısıtlar

- Tekli artı desteklenmez.
- Çok derin iç içe ifadeler `ValueError` ile reddedilir.
