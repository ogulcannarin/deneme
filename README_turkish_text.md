# Turkish Letter Transliterator

Converts the Turkish letters ç, ğ, ı, ö, ş, ü and their uppercase forms (Ç, Ğ, İ, Ö, Ş, Ü) in a UTF-8 text file to the plain ASCII letters c, g, i, o, s, u (C, G, I, O, S, U).

All other characters are kept as they are. The source file is not modified. If the target file already exists, it is overwritten.

## Usage

```
python transliterate.py SOURCE TARGET
```

Examples:

```
python transliterate.py metin.txt metin_ascii.txt
python transliterate.py notlar/ogrenci.txt /tmp/ogrenci_ascii.txt
```

If fewer than two paths are given, the program prints a usage message and exits with code 2.

## Files

- `turkish_text.py`: the transliteration table, `transliterate_text`, and `convert_file`.
- `transliterate.py`: the command-line entry point.
