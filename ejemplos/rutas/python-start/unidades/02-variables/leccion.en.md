<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Variables and arithmetic

With clear names, you can change an item's price in one place and recalculate everything that depends on it. The operators in this unit let you calculate totals, divide a quantity into groups, and work with measurements.

## Store numbers under names

In an assignment, Python evaluates the right side and stores the value under the name on the left. Use an integer, or `int`, to count whole items. A `float` can represent values with a fractional part, such as a price of `1.25`. Use a decimal point in your code. You can reuse a name as often as needed. If you reassign a price after calculating a total, the total keeps its original value until you calculate it again.

```python run
price = 1.25
quantity = 4
total = price * quantity
price = 2.5
print(total)
print(price * quantity)
```

Predict before running: which price went into the stored total? Which price does the last line use?

## Group operations

Python raises powers with `**` before it multiplies with `*` or divides with `/`. Multiplication and division happen before addition `+` and subtraction `-`. Use parentheses to change that order or make your intention clear. If you want the area of a square mosaic from its full side length, first decide which measurements add up to that length. Division with `/` returns a `float` even when one number divides evenly into the other.

```python run
width = 3
border = 2
print((width + border) ** 2)
print(width + border ** 2)
print(8 / 4)
```

Predict before running: which of the first two expressions squares the whole sum? How will the third result appear on screen?

## Divide into groups and check the remainder

To split a nonnegative quantity into groups of a positive size, floor division `//` gives you the number of full groups and `%` gives you the remainder. Together they let you recover the original count by multiplying the quotient by the group size and adding what was left. For negative numbers, `//` rounds down. For example, `-5 // 2` gives `-3`.

```python run
tracks = 14
per_disc = 4
print(tracks // per_disc)
print(tracks % per_disc)
```

Predict before running: if you change `tracks` to 16, what should the remainder be?

## Common mistakes

- Python does not read `1,25` as a decimal. Write `1.25` to express that value.
- Use `//` when you are counting full groups. The result of `14 / 4` includes the fractional part.
- With integers, `7 // 0` raises `ZeroDivisionError: integer division or modulo by zero`. The group size in this lesson must be positive.

## Try it

- Find the area of a square floor after adding a strip along each of two opposite edges.
- Divide 29 oranges into bags of 6. Check the quotient and remainder again with 30 and 31 oranges.
