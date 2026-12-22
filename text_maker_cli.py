"""Command-line interface for the random password generator."""

import argparse

from random_text_maker import generate_password

LENGTH_ERROR: str = "Uzunluk 1 veya daha buyuk bir tam sayi olmali"
LENGTH_PROMPT: str = "Sifre uzunlugu: "
EXTRAS_PROMPT: str = "Rakam ve sembol eklensin mi? (evet/hayir): "
YES_NO_RETRY: str = "Lutfen evet veya hayir yazin."


def parse_length(raw: str) -> int | None:
    try:
        value = int(raw.strip())
    except ValueError:
        return None
    if value < 1:
        return None
    return value


def ask_yes_no(prompt: str) -> bool:
    while True:
        answer = input(prompt).strip().lower()
        if answer == "evet":
            return True
        if answer == "hayir":
            return False
        print(YES_NO_RETRY)


def main() -> None:
    parser = argparse.ArgumentParser(description="Rastgele sifre uretici")
    parser.parse_args()

    try:
        raw_length = input(LENGTH_PROMPT)
    except EOFError:
        return

    length = parse_length(raw_length)
    if length is None:
        parser.error(LENGTH_ERROR)
        return

    try:
        include_extras = ask_yes_no(EXTRAS_PROMPT)
    except EOFError:
        return

    password = generate_password(length, include_extras)
    print("Sifre: " + password)


if __name__ == "__main__":
    main()
