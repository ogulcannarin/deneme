"""Türkçe komut satırı programı için paketleme listesi."""

import argparse
import unicodedata

from packing_list import PackingList

HELP_TEXT = 'Komutlar: ekle <ad>, işaretle <ad>, eksikler, liste, çık'


def handle_command(packing: PackingList, line: str) -> tuple[list[str], bool]:
    """Apply one typed line to the list.

    Returns the output lines and whether the program should keep running.
    """
    text = unicodedata.normalize('NFC', line).strip()
    if not text:
        return [], True

    parts = text.split(maxsplit=1)
    command = parts[0].lower()
    argument = parts[1].strip() if len(parts) > 1 else ''

    if command == 'çık':
        return ['Program kapatılıyor.'], False

    if command == 'ekle':
        if not argument:
            return ["Uyarı: 'ekle' komutundan sonra bir ad yazın."], True
        try:
            packing.add(argument)
        except ValueError as exc:
            return ['Uyarı: ' + str(exc)], True
        return ["'" + argument + "' listeye eklendi."], True

    if command == 'işaretle':
        if not argument:
            return ["Uyarı: 'işaretle' komutundan sonra bir ad yazın."], True
        try:
            packing.pack(argument)
        except ValueError as exc:
            return ['Uyarı: ' + str(exc)], True
        return ["'" + argument + "' paketlendi olarak işaretlendi."], True

    if command == 'eksikler':
        missing_items = packing.missing()
        if not missing_items:
            return ['Eksik öğe yok.'], True
        return list(missing_items), True

    if command == 'liste':
        entries = packing.entries()
        if not entries:
            return ['Liste boş.'], True
        lines = []
        for item, packed in entries:
            status = 'paketlendi' if packed else 'eksik'
            lines.append(item + ' - ' + status)
        return lines, True

    return ['Uyarı: bilinmeyen komut: ' + parts[0] + '. ' + HELP_TEXT], True


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Türkçe paketleme listesi programı. Liste yalnızca çalışma süresince tutulur.'
    )
    parser.parse_args()

    packing = PackingList()
    print(HELP_TEXT)
    try:
        while True:
            try:
                line = input()
            except EOFError:
                break
            output, keep_running = handle_command(packing, line)
            for out_line in output:
                print(out_line)
            if not keep_running:
                break
    except KeyboardInterrupt:
        print()


if __name__ == '__main__':
    main()
