# Aidat Takip Programı

Apartman aidat ödemelerini komut satırından takip eder. Kayıtlar çalıştırılan klasördeki `aidat.json` dosyasında saklanır.

## Kullanım

```
python aidat.py daire 1
python aidat.py aidat 2024-01 500
python aidat.py ode 1 2024-01 200
python aidat.py borc 1
python aidat.py ozet 2024-01
```

Komutlar: `daire <no>`, `aidat <ay> <tutar>`, `ode <no> <ay> <tutar>`, `borc <no>`, `ozet <ay>`. Ay `YYYY-AA` biçiminde, tutarlar tam lira ve daire numarası pozitif tam sayı olmalıdır.
