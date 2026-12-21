"""Komut satiri uygulamasi: ilac saatlerini ve kalan adetleri takip eder."""

import argparse
import os
from dataclasses import dataclass, field
from typing import Callable

from pill_schedule_store import Tracker, load_tracker, save_tracker, validate_time

HELP_TEXT = "Komutlar: add <ilac adi> <HH:MM[,HH:MM...]> <adet> | count <ilac adi> <adet> | list | quit"


@dataclass
class Command:
    kind: str
    name: str = ""
    times: list[str] = field(default_factory=list)
    count: int = 0


def _parse_count(token: str) -> int:
    if not token or any(ch not in "0123456789" for ch in token):
        raise ValueError(f"Adet tam sayi olmalidir: '{token}'.")
    return int(token)


def parse_command(line: str) -> Command:
    """Parse one typed line into a Command; raise ValueError for malformed input."""
    tokens = line.split()
    if not tokens:
        raise ValueError("Bos satir.")
    keyword = tokens[0].lower()
    if keyword in ("list", "quit"):
        if len(tokens) != 1:
            raise ValueError(f"'{keyword}' komutunun ek bilgisi olamaz.")
        return Command(kind=keyword)
    if keyword == "add":
        if len(tokens) < 4:
            raise ValueError("Kullanim: add <ilac adi> <HH:MM[,HH:MM...]> <adet>")
        count = _parse_count(tokens[-1])
        times = [validate_time(part) for part in tokens[-2].split(",")]
        return Command(kind="add", name=" ".join(tokens[1:-2]), times=times, count=count)
    if keyword == "count":
        if len(tokens) < 3:
            raise ValueError("Kullanim: count <ilac adi> <adet>")
        count = _parse_count(tokens[-1])
        return Command(kind="count", name=" ".join(tokens[1:-1]), count=count)
    raise ValueError(f"Bilinmeyen komut: '{tokens[0]}'. {HELP_TEXT}")


def _execute(tracker: Tracker, command: Command, write: Callable[[str], None]) -> None:
    if command.kind == "list":
        lines = tracker.summary()
        if not lines:
            write("Kayitli ilac yok.")
        for line in lines:
            write(line)
    elif command.kind == "add":
        tracker.add(command.name, command.times, command.count)
        write(f"Eklendi: {command.name}")
    elif command.kind == "count":
        tracker.set_count(command.name, command.count)
        write(f"Kalan adet guncellendi: {command.name} -> {command.count}")


def run_session(
    tracker: Tracker,
    read_line: Callable[[], str],
    write: Callable[[str], None],
) -> None:
    """Run the command loop until quit or end of input; errors are reported, not raised."""
    while True:
        try:
            line = read_line()
        except EOFError:
            return
        if not line.strip():
            continue
        try:
            command = parse_command(line)
        except ValueError as exc:
            write(f"Hata: {exc}")
            continue
        if command.kind == "quit":
            return
        try:
            _execute(tracker, command, write)
        except KeyError as exc:
            write(f"Hata: {exc.args[0]}")
        except ValueError as exc:
            write(f"Hata: {exc}")


def _open_tracker(parser: argparse.ArgumentParser, path: str) -> Tracker:
    if not os.path.exists(path):
        return Tracker()
    try:
        return load_tracker(path)
    except ValueError as exc:
        parser.error(str(exc))
    except OSError as exc:
        parser.error(f"Veri dosyasi okunamadi: {exc}")


def _write_line(text: str) -> None:
    print(text)


def _read_line() -> str:
    return input()


def main() -> None:
    parser = argparse.ArgumentParser(description="Ilac saatlerini ve kalan adetleri takip eder.")
    parser.add_argument("data_file", help="JSON veri dosyasinin yolu (ornek: ilaclar.json)")
    args = parser.parse_args()
    tracker = _open_tracker(parser, args.data_file)
    _write_line(HELP_TEXT)
    run_session(tracker, _read_line, _write_line)
    try:
        save_tracker(tracker, args.data_file)
    except OSError as exc:
        parser.error(f"Veri dosyasi yazilamadi: {exc}")


if __name__ == "__main__":
    main()
