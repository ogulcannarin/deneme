# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `crossword_grid.test.ts`, the acceptance suite the task owner approved before any code was written (ts1847ca992854).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 31 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| placeWord > Kelime uzunluğu yuva uzunluğundan farklıysa placeWord RangeError fırlatır: .. için ABC ve A | passed |
| placeWord > Kelimede yalnız A-Z dışında karakter varsa placeWord RangeError fırlatır: .. için ab, A1 ve A. | passed |
| placeWord > Var olmayan yuva numarası ya da yönü için placeWord RangeError fırlatır: ..# ve ... için across 2 ve down 3 | passed |
| placeWord > Yazılı harfle aynı harf çelişki sayılmaz: A. için across 1 ile AB sonucu AB | passed |
| placeWord > Yazılı harfle farklı harf çelişkidir: A. için across 1 ile BC RangeError fırlatır | passed |
| placeWord > placeWord aşağı yuvaya kelimeyi yazar: ..# ve ... için down 2 ile QR sonucu .Q# ve .R. | passed |
| placeWord > placeWord giriş ızgarasını değiştirmez ve yeni bir dizi döner | passed |
| placeWord > placeWord sağa yuvaya kelimeyi yazar: ..# ve ... için across 3 ile XYZ sonucu ..# ve XYZ | passed |
| solve > 3x3 açık ızgara ve 300 kelimelik listede solve birkaç saniye içinde geçerli bir çözüm verir: her yuva listedeki  | passed |
| solve > Aynı kelime iki kez listelenirse iki yuvada kullanılabilir: .. ve .. ile dört AA sonucu AA ve AA | passed |
| solve > Baştan dolu yuva listedeki bir kelimeyi kullanır: AB ve .. ile AB, CD, AC, BD listesi için sonuç AB ve CD | passed |
| solve > Her listedeki öğe en çok bir kez kullanılır: .. ve .. ile üç AA için solve null döner | passed |
| solve > Listede kullanılmayan kelime olabilir: A. ile AB ve CD listesi için sonuç AB | passed |
| solve > Yazılı harfle çelişen yuva için solve null döner: A. ile BC | passed |
| solve > Yazılı harfler değişmez ve yuvaya girmeyen kareler kalır: A.# ve ..# ile sonuçta (0,0) A, (0,2) #, (1,2) # ve bo | passed |
| solve > Yeterli farklı kelime yoksa solve null döner: .. ve .. ile AB, AC | passed |
| solve > solve giriş ızgarasını ve kelime listesini değiştirmez | passed |
| solve > solve her yuvayı listedeki farklı bir kelimeyle doldurur: .. ve .. için AB, CD, AC, BD listesinde sonuç dört yuv | passed |
| solve > Çözüm yoksa solve null döner: ... ile AB ve CD (uzunluk tutmuyor) | passed |
| solve > Örnek ..# ve ... için XYZ, PQ, PX, QY listesiyle solve sonucu PQ# ve XYZ olur | passed |
| yuvalar > Aynı geçersiz ızgaralar placeWord ve solve için de RangeError fırlatır | passed |
| yuvalar > Aynı karede başlayan across ve down yuvalar aynı numarayı paylaşır: .. ve .. için across numaraları 1 ve 3, do | passed |
| yuvalar > Boş dizi, boş satır, farklı uzunluklu satır ve geçersiz karakter içeren ızgara findSlots için RangeError fırla | passed |
| yuvalar > En az iki karelik dizi yuvadır: ..# ızgarasında yalnız across 1 (uzunluk 2, pattern ..) bulunur | passed |
| yuvalar > Numara yalnız yuva başlayan karelere verilir: #. ve .. ızgarasında across 2 (satır 1, sütun 0) ve down 1 (satı | passed |
| yuvalar > Pattern içeriği gösterir: A.B ızgarasında across 1 uzunluk 3 ve pattern A.B ile döner | passed |
| yuvalar > Siyah kare yuvayı böler: ..#.. ızgarasında across 1 sütun 0 ve across 2 sütun 3, ikisi de uzunluk 2 | passed |
| yuvalar > Tek kare yuva değildir: .#. ve # ızgaralarında findSlots boş dizi döner | passed |
| yuvalar > Yuva en uzun kesintisiz dizidir: .... ızgarasında tek across yuvası uzunluk 4 ve pattern .... ile döner | passed |
| yuvalar > findSlots önce bütün across yuvalarını, sonra down yuvalarını numara sırasıyla verir: .. ve .. için yön sırası | passed |
| yuvalar > Örnek ızgara [..#, ...] için dört yuva numara, yön, satır, sütun, uzunluk ve pattern ile döner | passed |
