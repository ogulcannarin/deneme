from lig_tablo import Lig


def tablo_metni(lig: Lig) -> str:
    satirlar: list[str] = []
    for satir in lig.tablo():
        av: int = satir["AV"]
        if av > 0:
            av_metni: str = "+" + str(av)
        elif av < 0:
            av_metni = str(av)
        else:
            av_metni = "0"
        satirlar.append(
            str(satir["sira"]) + ". " + str(satir["takim"])
            + " O:" + str(satir["O"])
            + " G:" + str(satir["G"])
            + " B:" + str(satir["B"])
            + " M:" + str(satir["M"])
            + " " + str(satir["AG"]) + "-" + str(satir["YG"])
            + " " + av_metni
            + " P:" + str(satir["P"])
        )
    return "\n".join(satirlar)
