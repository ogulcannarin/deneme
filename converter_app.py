'''Interactive command-line unit converter.

Each conversion is typed as four lines: a category text (length, weight or
temperature, English or Turkish keywords), the value, the source unit and the
target unit. When the category text is not recognised, the category is
inferred from the unit names. Type q, quit or exit to stop; end of input also
stops the program normally.
'''

import argparse
from typing import Callable

from unit_math import convert_length, convert_temperature, convert_weight, unit_category

CONVERTERS: dict[str, Callable[[float, str, str], float]] = {
    'length': convert_length,
    'weight': convert_weight,
    'temperature': convert_temperature,
}

CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    'length': ('length', 'uzunluk', 'mesafe'),
    'weight': ('weight', 'agirlik', 'ağırlık', 'kutle', 'kütle', 'mass'),
    'temperature': ('temperature', 'sicaklik', 'sıcaklık'),
}

QUIT_WORDS: frozenset[str] = frozenset({'q', 'quit', 'exit'})


def category_from_text(text: str) -> str | None:
    '''Return the category named in the text, or None if none is recognised.'''
    lowered = text.strip().lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in lowered:
                return category
    return None


def format_result(result: float) -> str:
    '''Format a result with up to 12 significant digits.'''
    if result == 0:
        result = 0.0
    return format(result, '.12g')


def convert_block(hint: str, value_text: str, from_unit: str, to_unit: str) -> str:
    '''Perform one conversion and return the text to show the person.'''
    try:
        value = float(value_text)
    except ValueError:
        return 'Error: not a number: {}'.format(value_text.strip())

    category = category_from_text(hint) or unit_category(from_unit)
    if category is None:
        return 'Error: unknown unit: {}'.format(from_unit)

    try:
        result = CONVERTERS[category](value, from_unit, to_unit)
    except ValueError as error:
        return 'Error: {}'.format(error)
    return format_result(result)


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Convert length, weight and temperature units. '
        'Type each conversion as: category, value, from-unit, to-unit.'
    )
    parser.parse_args()

    while True:
        try:
            header = input()
            if header.strip().lower() in QUIT_WORDS:
                return
            value_text = input()
            from_unit = input().strip()
            to_unit = input().strip()
        except EOFError:
            return
        print(convert_block(header, value_text, from_unit, to_unit))


if __name__ == '__main__':
    main()
