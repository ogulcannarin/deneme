# Satranç Kuralları Motoru

Yalnız Python standart kütüphanesiyle yazılmış satranç kuralları kütüphanesi.

## Modüller

- chess_board.py: Position (değişmez konum), kare yardımcıları ve piece_at.
- chess_fen.py: START, parse_fen ve to_fen.
- chess_moves.py: legal_moves, is_check, apply_move ve count_positions (perft).
- chess_san.py: to_san ve from_san (kısa yazım).
- chess_game.py: Game sınıfı; hamle oynama, geri alma, durum, sonuç, berabere isteği ve PGN çıktısı.

## Kullanım

Kareler 'a1' - 'h8' biçimindedir; taşlar FEN harfleriyle gösterilir ('P' beyaz piyon, 'k' siyah şah); taraf 'w' ya da 'b'dir.

```
from chess_game import Game

game = Game()
game.play('e4')
game.play('Nf6')
print(game.history())
print(game.status(), game.result())
```

## Tasarım

Konumlar değişmezdir; her hamle yeni bir Position üretir. Sözde-yasal hamleler, hamlenin uygulanıp kendi şahın tehdit altında kalmadığının kontrol edilmesiyle filtrelenir.