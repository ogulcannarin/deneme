# yol_masrafi

Araç yakıt masrafını, yolcuların binip indiği duraklara göre paylaştıran bir Python modülü.

## Kullanım

```python
from yol_masrafi import calculate_shares

stops = ["A", "B", "C", "D"]
distances = [10, 10, 20]          # her durak arası km; len(stops) - 1 uzunluğunda
passengers = {
    "p1": ("A", "D"),            # (biniş durağı, iniş durağı)
    "p2": ("B", "C"),
}

shares = calculate_shares(80, stops, distances, passengers)
# {'p1': ..., 'p2': ...}
```

## Kurallar

- Toplam yakıt masrafı tek bir tutar olarak verilir.
- Her parçanın masrafı, parça km'sinin toplam km'ye oranıyla hesaplanır.
- Bir parçanın masrafı yalnızca o parçada araçta bulunan yolcular arasında eşit bölünür.
- Kimsenin bulunmadığı parçanın masrafı kimseye yazılmaz; bu nedenle paylar toplamı toplam masrafın altında kalabilir.
- Her yolcunun toplam payı ayrı ayrı 2 ondalığa (kuruş) yuvarlanır (ROUND_HALF_UP). Yuvarlama farkı dağıtılmaz; paylar toplamı toplam masraftan birkaç kuruş farklı olabilir.
- Geçersiz girdiler `ValueError` fırlatır: rotada olmayan biniş/iniş durağı, iniş durağının binişten önce veya eşit olması, tekrarlanan duraklar, sıfır veya negatif mesafe, mesafe listesinin uzunluğunun `len(stops) - 1` ile uyuşmaması.
