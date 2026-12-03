<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Your first program

In this unit you write text to the console and decide where each line ends. The **console** is the text window where the program's output appears. You will also understand the mold that surrounds every C++ program.

## The mold we always write

Every program in this route starts the same way:

```cpp run
#include <iostream>

int main() {
    std::cout << "Hi" << '\n';
    return 0;
}
```

Predict before you run: does `Hi` come out with quotes or without them?

Piece by piece:

- `#include <iostream>` brings in the input and output tools, like `std::cout`. Without this line, the compiler does not know what `std::cout` is.
- `int main()` is the starting point. The program starts running at the first line inside its braces `{ }`.
- `return 0;` ends `main` and tells the system that everything went fine. The `int` in front means `main` gives back a whole number, that `0`.
- `std::` is like a family name: it says that `cout` comes from the C++ standard library, the collection of tools that ships with the language.

Some tutorials write `using namespace std;` to avoid repeating `std::`, but here we always write it because it shows where each name comes from and avoids clashes with your own names as programs grow.

It is fine if this is not fully clear yet. Functions like `main` are explained in unit 6. For now, copy the mold and write your code between the braces.

## Writing with std::cout and <<

`std::cout` is the console output. The `<<` operator pushes whatever is on its right into that output. An **operator** is a symbol that performs an operation, like `+` or `<<`. You can chain several `<<` in the same statement. A **statement** is a complete instruction and ends with `;`.

```cpp run
#include <iostream>

int main() {
    std::cout << "Score: " << 42 << '\n';
    std::cout << "A" << "B" << "C" << '\n';
    return 0;
}
```

Predict before you run: is there a space between `Score:` and `42`? And between `A`, `B` and `C`?

Text between double quotes is called a **string** (`"Score: "`). It is printed exactly as written, spaces included. Numbers without quotes, like `42`, can be printed too. C++ never adds spaces on its own: if you want them, write them inside the quotes.

## Ending the line: '\n' and std::endl

`std::cout` does not move to a new line by itself. To end a line you have two options:

- `'\n'`: the newline character. It goes between single quotes because it is a single character. It can also go inside a string: `"Hi\n"`.
- `std::endl`: ends the line and also flushes the output, which means it sends it to the screen right away. It is a little slower.

Both give the same output. In this route we mostly use `'\n'`.

```cpp run
#include <iostream>

int main() {
    std::cout << "one";
    std::cout << "two" << '\n';
    std::cout << "three" << std::endl;
    std::cout << '\n';
    std::cout << "four\nfive\n";
    return 0;
}
```

Predict before you run: how many lines come out? Where is there an empty line?

## Comments

A **comment** is text for people: the compiler ignores it. `//` comments out the rest of the line. `/* ... */` comments out everything in between, even across several lines.

```cpp run
#include <iostream>

int main() {
    // Title of the report
    std::cout << "Report" << '\n';
    /* The next line is turned off:
    std::cout << "Draft" << '\n';
    */
    std::cout << "End" << '\n'; // last line
    return 0;
}
```

Predict before you run: does `Draft` appear in the output?

Comments are for explaining your intent and for switching code off while you try something, without deleting it.

## Common errors

If you forget `#include <iostream>`:

```text
main.cpp:2:10: error: 'cout' is not a member of 'std'
note: 'std::cout' is defined in header '<iostream>'; this is probably fixable by adding '#include <iostream>'
```

It means: "I don't know any `cout` inside `std`". The note gives you the fix: add `#include <iostream>` at the top.

If you write `cout` without `std::`:

```text
main.cpp:4:5: error: 'cout' was not declared in this scope; did you mean 'std::cout'?
```

"Declared" means the compiler knows that name. Fix: write `std::cout`.

If you forget to close a brace `}`:

```text
main.cpp:5:14: error: expected '}' at end of input
main.cpp:3:12: note: to match this '{'
```

The compiler reached the end of the file still waiting for a `}`. The note shows which `{` was left open.

And one error with no message: if you forget `'\n'`, everything comes out stuck together on one line. The compiler does not complain, but Dojo will mark the output as different.

## New words

- **Console**: the text window where output appears.
- **Mold**: `#include <iostream>`, `int main() { ... }` and `return 0;`, the lines we always write.
- **Standard library**: the tools that ship with C++. Example: `std::cout`.
- **Operator**: a symbol that performs an operation. Example: `<<`.
- **Statement**: a complete instruction that ends with `;`. Example: `return 0;`.
- **String**: text between double quotes. Example: `"Hi"`.
- **Newline**: `'\n'` or `std::endl`, they end the current line.
- **Comment**: text the compiler ignores. Example: `// note`.
