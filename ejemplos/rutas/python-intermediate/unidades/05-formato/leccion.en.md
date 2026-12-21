<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Formatted text

## Why it matters

A report is easier to scan when each field lands in the same column on every row. With the tools in this unit, you can separate incoming fields, clean up their edges, and choose how to display them while keeping the original values for calculations.

## Align the columns

In an f-string, the part after the colon controls how the value is displayed. In `{price:>8.2f}`, `>` aligns the number to the right, 8 sets a minimum width, and `.2f` displays two decimal places. For a name you can use `<` to put the padding on the right. Use `^` to center a field. The bars in the example make padding visible, even at the end of a field.

```python run
rows = [("A", 7.5), ("BBB", 0.25), ("LONG CODE", -12.75)]
for code, price in rows:
    print(f"|{code:<6}|{price:>8.2f}|")
```

Predict before you run: Which row has a code that takes up more than six characters? Where do the spaces go for the shortest number?

## Split off one field

When a record starts with a code followed by a note, only the first separator may mark a field boundary. Call `split` with the separator and a limit of 1. Once you have the two fields, use `strip()` on each one to trim its edges. Trimming the whole line first leaves the spaces around the separator in place. Spaces between words in the note are preserved.

```python run
record = "  B : check gate: east  "
code, note = record.split(":", 1)
print(f"[{code.strip()}]")
print(f"[{note.strip()}]")
```

Predict before you run: Does the second colon appear in either field? What would remain if the first separator were followed only by spaces?

## Join pieces with a separator

When building a row, you may know its columns ahead of time and put them in one f-string. For a varying number of pieces, use `join`. Call it on the separator and pass it a collection of strings. It inserts the separator between neighboring pieces. With no pieces, it returns an empty string. If your pieces are numbers, turn them into strings with the format you want before joining them.

```python run
readings = [3.5, -1, 2.25]
parts = [f"{reading:.2f}" for reading in readings]
print(" / ".join(parts))
```

Predict before you run: How many separators are printed? If you keep just one reading, does any slash remain?

## Common mistakes

- Width is a minimum. A longer label takes up its full length. Choose the width based on the data when you need even columns.
- Unpacking an unlimited `split` can raise `ValueError: too many values to unpack (expected 2)` when the note contains another separator.
- `', '.join([1, 2])` raises `TypeError: sequence item 0: expected str instance, int found`. Format each item as a string before the call.

## Try it

- Make a three-product table with a name, quantity, and price. Mark the column edges with bars to check the alignment.
- Read a note that starts with a code and contains several colons. Print the code and the trimmed note with a bar between them.
