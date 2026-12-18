# league_table

Amatör futbol ligi için standart kütüphane ile yazılmış puan durumu modülü.

## Kullanım

```python
from league_table import League

lig = League(['Ankara', 'Bursa', 'Cankiri', 'Dinar'])
lig.record('Ankara', 'Cankiri', 1, 0)
lig.record('Bursa', 'Dinar', 3, 0)
print(lig.standings())
print(lig.form('Ankara'))
```

## Kurallar

- Galibiyet 3 puan, beraberlik 1 puan, mağlubiyet 0 puan.
- Sıralama: puan, averaj (atılan - yenilen gol), atılan gol, eşit takımların kendi aralarındaki maçlardan elde ettikleri puan, Türk alfabesi sırası.
- `form(takim, n)`: takımın son `n` maç sonucu (en eski solda) W/D/L olarak döner. Kayıtlı maç `n`'den azsa mevcut sonuçların tamamı döner.
- Aynı (ev sahibi, deplasman) çifti ikinci kez kaydedilemez; (A, B) ve (B, A) ayrı maçlardır.
- Hatalı bir `record` çağrısı durumu değiştirmez.

## Hatalar

- Bilinmeyen takım: `KeyError`
- Aynı takım adı, kendisiyle maç, negatif gol, tekrar eden maç: `ValueError`
