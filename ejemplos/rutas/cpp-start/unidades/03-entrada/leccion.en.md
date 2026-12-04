<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Reading input

A program that always prints the same thing is not very useful. In this unit you read data from **standard input**: the text that reaches the program from outside. In Dojo, that text is what you type in the input box, one line per row.

Every example in this unit **needs input**. Before you press ▶ Run, type in the box what each example says.

## std::cin and >>

`std::cin` is the input, just as `std::cout` is the output. The `>>` operator takes a value out of the input and stores it in a variable. Look at the direction of the arrows: the data goes from `std::cin` into the variable.

```cpp run
#include <iostream>

int main() {
    int a;
    int b;
    std::cin >> a >> b;
    std::cout << a + b << '\n';
    return 0;
}
```

Input to try: `3` on one line and `4` on the next.

Predict before you run: what comes out? And if you type `3 4` on a single line?

`>>` skips spaces and newlines, and reads up to the next space. That is why it does not matter whether the numbers are on the same line or on different lines. `>>` also reads in the variable's type: into an `int` it reads a whole number, into a `double` a number with decimals, into a `std::string` one word.

## std::getline: a whole line

With `>>`, a `std::string` gets only one word. If the text has spaces, like a full name, use `std::getline(std::cin, variable)`. It reads the whole line, spaces included, up to the newline.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string word;
    std::string line;
    std::cin >> word;
    std::getline(std::cin >> std::ws, line);
    std::cout << "[" << word << "]" << '\n';
    std::cout << "[" << line << "]" << '\n';
    return 0;
}
```

Input to try: `hello` on the first line and `Ada Lovelace` on the second.

Predict before you run: what ends up inside each pair of brackets?

What does `std::cin >> std::ws` do? After `std::cin >> word`, the newline that came after `hello` is still waiting in the input. If you call `std::getline` right after, it reads that empty leftover and gives you an empty line. `std::ws` skips the pending spaces and newlines before reading. Rule of thumb: if you mix `>>` and `std::getline`, write `std::getline(std::cin >> std::ws, line)`.

## From text to number: std::stoi and std::stod

Sometimes you have a number stored as text, for example because you read the whole line. To convert it:

- `std::stoi(text)` turns text into an `int` ("string to int").
- `std::stod(text)` turns text into a `double` ("string to double").
- `std::to_string(number)` does the opposite: number to text.

All three need `#include <string>`.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string text;
    std::getline(std::cin, text);
    int number = std::stoi(text);
    std::cout << number * 2 << '\n';
    std::cout << text + text << '\n';
    return 0;
}
```

Input to try: `21`.

Predict before you run: what does `*` do with the number? And `+` with the text?

With numbers, `+` adds. With `std::string`, `+` **concatenates**: it sticks one text after another. That is why `"21" + "21"` gives `2121`.

## Between int and double

Storing a `double` in an `int` drops the decimals without rounding. To do it on purpose, and make it visible, use `static_cast<int>(value)`. The other way round, `static_cast<double>(value)` turns a whole number into a decimal one before dividing.

```cpp run
#include <iostream>

int main() {
    double price = 9.99;
    int whole = static_cast<int>(price);
    int total = 7;
    int people = 2;
    std::cout << whole << '\n';
    std::cout << static_cast<double>(total) / people << '\n';
    return 0;
}
```

This example needs no input.

Predict before you run: is `whole` 9 or 10?

## Common errors

Converting text that is not a number with `std::stoi`, for example `abc`. It compiles fine, but when it runs it stops with:

```text
terminate called after throwing an instance of 'std::invalid_argument'
  what():  stoi
```

It means: "`stoi` got something that is not a number". Check which line you are converting and that the input has the expected format.

Reading text into an `int` with `>>`: if the input is `abc` and you do `std::cin >> number;`, no message appears. The read fails silently and `number` stays at `0`. If your program prints `0` for no reason, check the order and the type of what you read.

Forgetting `std::ws` when you mix `>>` with `std::getline`: no message either, but the line you read comes out empty.

## New words

- **Standard input**: the text the program receives. In Dojo, the input box.
- **`std::cin`**: the input; with `>>` you read a value. Example: `std::cin >> age;`.
- **`std::getline`**: reads a whole line with its spaces. Example: `std::getline(std::cin, line);`.
- **`std::ws`**: skips pending spaces and newlines before reading.
- **Concatenate**: stick texts together with `+`. Example: `"ab" + std::string("c")` gives `abc`.
- **`std::stoi` / `std::stod`**: text to `int` / `double`. Example: `std::stoi("42")`.
- **`std::to_string`**: number to text. Example: `std::to_string(7)`.
- **`static_cast`**: an explicit conversion between types. Example: `static_cast<int>(9.99)` gives `9`.
