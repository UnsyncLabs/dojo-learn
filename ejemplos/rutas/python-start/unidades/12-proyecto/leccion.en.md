<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Inventory report project

**Batch**. A quantity of one product that arrives together. `B:3` records a batch of three units of B.

**Subtotal**. The sum for one part of the report. The subtotal for B adds only quantities of B.

A workshop receives one line per batch with a product code and a quantity. You'll turn those lines into a report with the total number of units, the number of invalid lines, the number of distinct products, and a subtotal per product. Test each piece on its own before putting them together.

## Split and validate a record

The format is `code:quantity`. The allowed codes are uppercase `A`, `B`, and `C`. Both fields allow surrounding whitespace, and the quantity must convert with `int()` and be at least zero. Define a function that takes one line. Check the shape, the code, the conversion, and the sign in that order. The function can return a two-element list for an accepted line and an empty list for a rejected one. Test the shape and the code first.

```python run
def read_fields(line):
    fields = line.split(":")
    if len(fields) != 2:
        return []
    code = fields[0].strip()
    allowed = {"A", "B", "C"}
    if code not in allowed:
        return []
    return [code, fields[1].strip()]

print(read_fields(" A : 3 "))
print(read_fields("D:2"))
```

Predict before you run: Which line gives you an empty list? What type is the second element of the other list? Now add the conversion and sign check to your function.

Check the example output.

```text
['A', '3']
[]
```

## Read until the end of input

**End of input**. The point at which there is no next line. `input()` signals it with `EOFError`.

Use `input()` to read a line from standard input, also called stdin. When there are no lines left, `input()` raises `EOFError`. Catch it around the read to end the loop. A blank line still counts as a line read. In the input box, enter `B:1`, a blank line, and `A:0`. In the finished program, validate each line inside the loop and increment a counter when the function returns an empty list.

```python run
read_count = 0
while True:
    try:
        line = input()
    except EOFError:
        break
    read_count = read_count + 1
print(read_count)
```

Predict before you run: How many reads succeed? What is the output with an empty input box?

Check the example output.

```text
3
```

## Accumulate by product

After validating a line, take the two elements returned by your function. Add the quantity to the grand total and to the subtotal for that code. A dictionary lets you start each subtotal at zero with `get()`. Store each update even if the quantity was zero. A valid line with zero records that the product appeared. The list in this trial run contains three already validated records so you can follow the updates.

```python run
amounts = {}
for record in [["B", 2], ["A", 0], ["B", 3]]:
    code, quantity = record
    amounts[code] = amounts.get(code, 0) + quantity
print(amounts)
```

Predict before you run: What is the subtotal for `B`? Does `A` appear even though its quantity is zero?

Check the example output.

```text
{'B': 5, 'A': 0}
```

## Print after reading

When the loop ends, print the grand total, the number of invalid lines, and the number of distinct products on separate lines. Then print one `code=subtotal` line per product in order of first valid appearance. `items()` preserves that order. This trial run formats just the subtotals. Check the full report with empty input and with input that repeats a code.

```python run
amounts = {"B": 5, "A": 0}
amounts["B"] = 7
for code, quantity in amounts.items():
    print(code, quantity, sep="=")
```

Predict before you run: Which line comes first? How many times does `B` appear?

Check the example output.

```text
B=7
A=0
```

## Common errors

Calling `input()` with no lines available signals the end of input. Catch `EOFError` around the read and leave the loop. Keep reading if you just received a blank line. The message looks like this.

```text
EOFError: EOF when reading a line
```

- Assigning each quantity as the subtotal discards the previous quantities for that code.
- Sorting keys before printing changes the arrival order. Test with a code that appears first in the input and later in the alphabet.

## Try it

- Try an invalid batch followed by the first valid batch for the same code and see when it shows up in the report.
- Make a version that prints how many valid batches each product had. Include a batch of zero units.

## New words

- **Batch**. A quantity of one product that arrives together.
- **Subtotal**. The sum for one part of the report.
- **End of input**. The point at which there is no next line.
