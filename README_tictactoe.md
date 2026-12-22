# XOX (Tic-Tac-Toe)

Iki kisinin ayni bilgisayarda sirayla oynayabilecegi terminal XOX oyunu.

## Calistirma

```
python xox.py
```

Oyun bos bir tahta gosterir ve X ile baslar. Her hamlede satir ve sutun numarasini (1-3) bosluk birakarak yazin:

```
X sirasi (satir sutun): 2 2
O sirasi (satir sutun): 1 1
```

Bir hamlede bir kisi ust uste 3 ayni isareti (satir, sutun veya kosegen) olusturursa oyun `Winner: X` veya `Winner: O` yazarak biter. Tahta dolar ve kazanan olmazsa `Draw` yazilir. Girdi sonlandiginda (Ctrl+D / Ctrl+Z) program sonlanir.

## Dosyalar

- `tictactoe.py`: tahta modeli ve kurallar (`Board`, `winner`, `is_draw`, `render_lines`).
- `xox.py`: terminal oyun dongusu.
