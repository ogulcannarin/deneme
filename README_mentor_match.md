# mentor_match

Universite ogrencilerini danismanlarla eslestiren saf Python (yalnizca standart kutuphane) modulu.

## Veri bicimi

- students: dict[str, list[str]] - ogrenci -> tercih ettigi danismanlar (en cok istedigi once).
- mentors: dict[str, tuple[int, list[str]]] - danisman -> (kontenjan, kabul ettigi ogrenciler, en cok istedigi once).

Bir cift yalnizca iki taraf da birbirini listelediyse mumkundur.

## Fonksiyonlar

- match(students, mentors): ogrenci-teklif eden ertelenmis kabul (Gale-Shapley, kontenjanli) algoritmasi ile kararli, ogrenci acisindan en iyi eslesmeyi dondurur. Her ogrenci sonuc sozlugunde bulunur; eslesemeyen ogrenci None alir.
- blocking_pairs(students, mentors, assignment): verilen atamadaki bloke eden (ogrenci, danisman) ciftlerini alfabetik sirali demet listesi olarak dondurur.

## Hatalar

Negatif kontenjan, bir tercih listesinde tekrar eden isim ve listede tanimsiz bir ogrenci ya da danisman ValueError firlatir. Girdi sozlukleri degistirilmez.
