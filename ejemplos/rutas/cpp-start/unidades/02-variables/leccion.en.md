<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Variables and arithmetic

So far your programs printed fixed text. Now you will store values, change them and calculate with them.

## A variable is a box with a name and a type

A **variable** is a named box where you keep a value. In C++ every box has a **type**: the kind of value it accepts. You create it by writing the type, the name and, usually, a starting value. This is called **declaring** the variable.

```cpp run
#include <iostream>

int main() {
    int apples = 5;
    std::cout << apples << '\n';
    std::cout << apples + 2 << '\n';
    return 0;
}
```

Predict before you run: which two numbers come out?

`int apples = 5;` creates a box `apples` of type `int` with a 5 inside. When you write `apples` without quotes, C++ uses what is in the box.

## The five basic types

| Type | Holds | Example |
|---|---|---|
| `int` | whole numbers | `int age = 19;` |
| `double` | numbers with decimals | `double price = 2.5;` |
| `char` | a single character, in single quotes | `char grade = 'A';` |
| `bool` | true or false | `bool open = true;` |
| `std::string` | text, in double quotes | `std::string name = "Ada";` |

`std::string` needs one more line in the mold: `#include <string>`.

```cpp run
#include <iostream>
#include <string>

int main() {
    int age = 19;
    double price = 2.5;
    char grade = 'A';
    bool open = true;
    std::string name = "Ada";
    std::cout << name << " " << age << " " << grade << '\n';
    std::cout << price << " " << open << '\n';
    return 0;
}
```

Predict before you run: how is `true` printed?

A `bool` comes out as `1` (true) or `0` (false). That is how `std::cout` writes it.

## Assigning: changing what is in the box

The `=` sign does not mean "is equal to". It means "store the value on the right in the box on the left". This is called **assignment**. The box already exists, so you don't repeat the type.

```cpp run
#include <iostream>

int main() {
    int points = 10;
    points = 25;
    points = points + 5;
    std::cout << points << '\n';
    return 0;
}
```

Predict before you run: does it print 10, 25 or 30?

`points = points + 5;` reads from right to left: first it calculates `points + 5` with the current value, then it stores the result in `points`.

## Arithmetic

The operators are `+` (add), `-` (subtract), `*` (multiply) and `/` (divide). As in maths, `*` and `/` go before `+` and `-`. Parentheses change the order.

```cpp run
#include <iostream>

int main() {
    std::cout << 2 + 3 * 4 << '\n';
    std::cout << (2 + 3) * 4 << '\n';
    std::cout << 7.0 / 2 << '\n';
    return 0;
}
```

Predict before you run: what is the value on each line?

## Integer division and remainder

Here is the most famous trap. If you divide two `int` values, the result is also an `int`: C++ drops the decimals. This is called **integer division**. To keep what is left over, use `%`, the **remainder** of the division.

```cpp run
#include <iostream>

int main() {
    int minutes = 135;
    std::cout << minutes / 60 << '\n';
    std::cout << minutes % 60 << '\n';
    std::cout << 7 / 2 << " " << 7.0 / 2 << '\n';
    return 0;
}
```

Predict before you run: how many hours and minutes are 135 minutes? What is the difference between `7 / 2` and `7.0 / 2`?

`135 / 60` gives `2` (full hours) and `135 % 60` gives `15` (minutes left over). If at least one of the two numbers is a `double`, the division keeps the decimals: `7.0 / 2` gives `3.5`. `%` only works with whole numbers.

## Common errors

Using a variable you have not declared, or with a misspelled name:

```text
main.cpp:6:18: error: 'total' was not declared in this scope
```

C++ does not know that name. Check that you declared it earlier with its type and that you spell it the same way: `Total` and `total` are different names.

Storing text in a number box:

```text
main.cpp:5:15: error: invalid conversion from 'const char*' to 'int' [-fpermissive]
    5 |     int age = "twenty";
```

"Invalid conversion": you are trying to put text into an `int`. Store the number without quotes (`int age = 20;`) or use `std::string`.

An error with no message: `int half = 7 / 2;` stores `3`, not `3.5`. If you need decimals, use `double` and write at least one number with a decimal point: `7.0 / 2`.

## New words

- **Variable**: a named box that holds a value. Example: `apples`.
- **Type**: the kind of value the box accepts. Example: `int`.
- **Declare**: create a variable with its type. Example: `int apples = 5;`.
- **Assignment**: storing a new value with `=`. Example: `points = 25;`.
- **`double`**: a number with decimals. Example: `2.5`.
- **`char`**: one character in single quotes. Example: `'A'`.
- **`bool`**: `true` or `false`; printed as `1` or `0`.
- **`std::string`**: text; needs `#include <string>`.
- **Integer division**: `/` between two `int` values, without decimals. Example: `7 / 2` is `3`.
- **Remainder**: what is left over from an integer division, with `%`. Example: `7 % 2` is `1`.
