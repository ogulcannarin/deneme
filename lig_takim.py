class Takim:
    def __init__(self, ad: str) -> None:
        if not isinstance(ad, str):
            raise ValueError("Takım adı metin olmalıdır")
        temiz: str = ad.strip()
        if not temiz:
            raise ValueError("Takım adı boş olamaz")
        self.ad: str = temiz
        self.oynanan: int = 0
        self.galibiyet: int = 0
        self.beraberlik: int = 0
        self.maglubiyet: int = 0
        self.atilan: int = 0
        self.yenilen: int = 0

    @property
    def averaj(self) -> int:
        return self.atilan - self.yenilen

    @property
    def puan(self) -> int:
        return 3 * self.galibiyet + self.beraberlik

    def sonuc_isle(self, atilan: int, yenilen: int) -> None:
        for deger in (atilan, yenilen):
            if isinstance(deger, bool) or not isinstance(deger, int):
                raise ValueError("Gol sayıları tam sayı olmalıdır")
            if deger < 0:
                raise ValueError("Gol sayıları negatif olamaz")
        self.oynanan += 1
        self.atilan += atilan
        self.yenilen += yenilen
        if atilan > yenilen:
            self.galibiyet += 1
        elif atilan == yenilen:
            self.beraberlik += 1
        else:
            self.maglubiyet += 1
