<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Input and type conversion

**Conversion**. Changing a value to another type. For example, `int("12")` turns text into an integer.

So far, the values your programs used were written into the code. With `input()`, the same program can work out the cost of different purchases. Start by deciding how the input is arranged and what the result should look like.

## Read one line at a time

**Text code**. Data kept as typed. The code `"007"` keeps its zeros.

Each call to `input()` reads the next line and removes its final line break. You get a string even when the line holds only digits. That lets you read names, codes, or labels exactly as entered. Leave the parentheses empty for challenges that ask you to print only a result. In the input box, enter `007` and `12` on two lines in that order.

```python run
ticket = input()
zone = input()
print(zone, ticket, sep="/")
```

Predict before you run: which value will be printed first? What happens to the zeros at the start of the ticket number?

Check the example output.

```text
12/007
```

## Convert before calculating

Use `int()` to turn text into a whole number and `float()` to get a number that can have a fractional part. Choose based on what each line represents. A count of bottles uses integers, while a measurement can have a decimal part. After conversion, you can multiply the values. Enter `3` on the first input line and `1.25` on the second. This example uses the first value as the quantity and the second as the unit price.

```python run
quantity = int(input())
price = float(input())
print(quantity * price)
```

Predict before you run: what total will you see? If you replace the second line with `2.0`, will the result still show a decimal part?

Check the example output.

```text
3.75
```

## Shape the result

**F-string**. Text that fills braces with values. If `n = 7`, `f"A{n}"` produces `"A7"`.

Use `str()` to turn a number into text before joining it to another string with `+`. An f-string starts with `f` before its opening quote and inserts the value of any expression inside braces. Add `:.2f` inside the braces to show exactly two decimal places, which comes in handy when you print a price. The format takes effect while building the text. The number is still available for later calculations. Enter `7` and `4.5` on separate lines in that order.

```python run
seat = int(input())
price = float(input())
print("A" + str(seat))
print(f"{price:.2f}")
```

Predict before you run: which line will contain a letter? How many decimal places will the printed price have?

Check the example output.

```text
A7
4.50
```

## Common errors

The text in `int("3.5")` represents a decimal, so the conversion fails. Use `float()` when input allows decimals. The message looks like this.

```text
ValueError: invalid literal for int() with base 10: '3.5'
```

- `"A" + 7` raises `TypeError: can only concatenate str (not "int") to str`. Turn the number into text before using `+`.
- If you forget the initial `f`, the braces and the name inside them remain literal parts of the string.

## Try it

- Read a code with leading zeros and a row number. Print them with a dot between them.
- Read the distance of one lap and the number of laps. Show the total distance with two decimal places.

## New words

- **Conversion**. Changing a value to another type.
- **Text code**. Data kept as typed.
- **F-string**. Text that fills braces with values.
