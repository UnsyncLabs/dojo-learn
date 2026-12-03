<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Parsing and errors

**Record**. A line whose pieces of data belong together. In `cabin, 12`, `cabin` and `12` are two fields in the record.

A record copied by hand may have extra separators or letters where you expected a quantity. Before doing any calculations, split the fields, check their shape, and try converting the ones that represent numbers. Then you can handle an invalid line and still use the remaining records.

## Split and count the fields

**Separator**. A character that divides the fields. The comma separates the two pieces of data in `cabin, 12`.

`split()` divides a string into a list. If you supply a separator such as a comma, it splits at every occurrence. Two consecutive commas leave an empty field between them. Check the number of fields before looking them up by index. When the format allows spaces around a field, remove them with `strip()`. Enter `cabin, 12` in the input box, then try again with `cabin,,12`.

```python run
fields = input().split(",")
if len(fields) == 2:
    print(fields[1].strip())
else:
    print("ERROR")
```

Predict before you run: Which of the two inputs gives you three fields? What happens if you leave the comma and delete the number?

Check the example output.

```text
12
```

## Handle an invalid conversion

**Exception**. A signal that interrupts normal execution. `int("fish")` raises `ValueError`.

`int()` can raise `ValueError` if a string doesn't represent an integer. Put the conversion inside `try` and use `except ValueError` to decide what to do in that case. Keep the `try` block limited to the operation whose error you expect. That way you know where the exception you're handling came from. Enter `7` to test the conversion, then change the input to `7.5`.

```python run
text = input()
try:
    quantity = int(text)
except ValueError:
    print("ERROR")
else:
    print(quantity + 1)
```

Predict before you run: Which input makes the `else` block run? What output do you expect if you enter `0`?

Check the example output.

```text
8
```

## Apply the rules for your data

An integer can be valid Python input and still fall outside the range your program accepts. Check the range after converting. If a loop handles independent records, `continue` lets you discard one and move to the next. Enter `-2`, `fish`, and `0` in the input box, one per line. This example counts how many usable nonnegative quantities it finds in the three lines.

```python run
accepted = 0
for record in range(3):
    text = input()
    try:
        quantity = int(text)
    except ValueError:
        continue
    if quantity < 0:
        continue
    accepted = accepted + 1
print(accepted)
```

Predict before you run: Which check rejects each of the first two lines? Does the third one count?

Check the example output.

```text
1
```

## Common errors

`int("7.5")` cannot convert that text to a whole number. If the format requires integers, catch `ValueError` and treat the reading as invalid. The message looks like this.

```text
ValueError: invalid literal for int() with base 10: '7.5'
```

- Looking up the second field of a line without a comma raises `IndexError: list index out of range`.
- Incrementing the counter before validating the line also counts discarded data.

## Try it

- Split a pair of fields at a slash and check that each field has something left after trimming whitespace.
- Read several integer measurements in a range that includes its endpoints and count how many fall outside it. Include an input that fails conversion.

## New words

- **Record**. A line whose pieces of data belong together.
- **Separator**. A character that divides the fields.
- **Exception**. A signal that interrupts normal execution.
