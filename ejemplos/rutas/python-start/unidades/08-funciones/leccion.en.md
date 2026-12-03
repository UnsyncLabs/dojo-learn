<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Functions and return values

**Function**. A named group of instructions. An area function can accept two dimensions.

When several parts of a program do the same calculation, give it a name so you can reuse it. A function also lets you test a rule with a small input, such as the cost of a zero-hour rental, before using it on a whole list of charges.

## Define, call, and return

**Parameter**. A name for a value the function expects. In `def area(width, depth):`, `width` is a parameter.

**Argument**. A value you supply when calling the function. In `area(4, 6)`, `4` is an argument.

Use `def` to write the function's name and the names of its parameters in parentheses. Indent the instructions that belong to the function. The definition prepares the code. When you call the function, the values you supply are arguments, and Python assigns them to the parameters for that call. `return` ends the function and hands a value back to its caller. You can store that result, use it in another calculation, or print it where you need it.

```python run
def area(width, depth):
    return width * depth

floor = area(4, 3)
shelf = area(2, 3)
print(floor + shelf)
```

Predict before you run: How many times does the multiplication happen? What number appears on the single line of output?

Check the example output.

```text
18
```

## Decide which values can be left out

Give a parameter a default if most calls use the same value. In the definition, write that value next to the parameter name. Put required parameters first and optional ones after them. When you pass arguments by position, their order follows the definition. This rental normally costs three units per hour, and a call can supply a different rate.

```python run
def rental_cost(hours, rate=3):
    return hours * rate

print(rental_cost(4))
print(rental_cost(4, 5))
print(rental_cost(0))
```

Predict before you run: Which rate does each call use? Does changing the rate in the second call affect the third?

Check the example output.

```text
12
20
0
```

## Track the scope of each name

**Scope**. The part of the code where you can use a name. The parameter `width` belongs to its function.

Inside a function, the parameters and any names you assign there are local to that call. A function can read a value from outside its body, but passing data as parameters makes its dependencies clear. This example has two variables called `total`. The local assignment computes its own result and leaves the outer value as it was. Follow the returned value to tell the two apart.

```python run
def with_deposit(price):
    total = price + 4
    return total

total = 10
print(with_deposit(total))
print(total)
```

Predict before you run: What value does `price` receive? Which `total` supplies the number on the last line?

Check the example output.

```text
14
10
```

## Common errors

`area(4)` supplies one measurement to a function that needs width and depth. Pass both arguments, for example `area(4, 6)`. The message looks like this.

```text
TypeError: area() missing 1 required positional argument: 'depth'
```

- `print()` inside a function displays text. If execution reaches the end without a `return`, the call returns `None`.
- Putting `print(price)` outside `with_deposit()` in this example raises `NameError: name 'price' is not defined`.

## Try it

- Define a ticket price calculation with a standard unit cost and test a special rate.
- Write a function that returns the count of readings above a threshold. Call it with an empty list and with a list of several readings.

## New words

- **Function**. A named group of instructions.
- **Parameter**. A name for a value the function expects.
- **Argument**. A value you supply when calling the function.
- **Scope**. The part of the code where you can use a name.
