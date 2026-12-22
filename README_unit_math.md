# Unit converter

A small Python 3.10 program that converts values between units of the same category:

- Length: mm, cm, m, km, in, ft, mi (the mile unit code is `mi`)
- Weight: g, kg, oz, lb
- Temperature: C, F, K

Conversions across categories (for example m to kg) are rejected with an error message.

## Files

- `unit_math.py`: pure conversion functions `convert_length`, `convert_weight` and `convert_temperature`.
- `converter_app.py`: the interactive command-line program.

## How to start it

Run the program from the folder that contains the files:

```
python converter_app.py
```

Each conversion is typed as four lines: the category (for example `length`), the value, the source unit and the target unit. Type `q` to stop, or end the input.

Example session:

```
$ python converter_app.py
length
2
km
m
2000
length
3
ft
in
36
q
```

For help:

```
python converter_app.py --help
```
