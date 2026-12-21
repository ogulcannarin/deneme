# Bitki Sulama Takipçisi

Bu program her bitkinin kendi sulama aralığını (gün) ve son sulama tarihini tutar. Hangi bitkinin sulama zamanının geldiğini gösterir. Veriler verilen JSON dosyasında saklanır, bu yüzden program yeniden başlatıldığında kayıtlar korunur.

## Kullanım

Programı, veri dosyasının yolunu ilk argüman olarak vererek başlatın:

```
python plant_watering_program.py bitkiler.json add Kaktus 3
python plant_watering_program.py bitkiler.json add 'Aloe Vera' 4
python plant_watering_program.py bitkiler.json water 'Aloe Vera' 2024-05-20
python plant_watering_program.py bitkiler.json list
python plant_watering_program.py bitkiler.json due 2024-06-03
```

Komut verilmezse program etkileşimli moda geçer ve satır satır komut okur. Bu modda ad birden çok kelimeden oluşabilir, son kelime ise aralık ya da tarih olarak alınır:

```
python plant_watering_program.py bitkiler.json
add Aloe Vera 4
water Aloe Vera 2024-05-20
quit
```

## Kurallar

- Her bitkinin sulama aralığı en az 1 gündür.
- Bitki adları boşluklar sadeleştirilerek eşleştirilir; büyük/küçük harf farkı önemlidir.
- Tarihler `YYYY-MM-DD` biçiminde verilmelidir.
- Hiç sulanmamış bitkiler her zaman sulama zamanı gelmiş sayılır.
- Bir bitki, son sulama tarihinden itibaren aralık kadar gün geçince (veya o tarihte) sulama zamanı gelmiş sayılır.
- Geçersiz girdilerde program hata mesajı gösterir ve çıkış kodu 2 ile sonlanır.
