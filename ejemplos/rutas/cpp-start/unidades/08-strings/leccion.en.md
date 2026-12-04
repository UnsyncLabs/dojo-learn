<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Working with text

You already use `std::string` to store words and sentences. Inside, a `std::string` is a lot like a vector: a row of characters (`char`), each with its index. Almost everything you learned in unit 7 works here.

## Indices and size

`text.size()` tells how many characters the text has, spaces included. `text[i]` is the character at position `i`, starting at 0.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string text = "Dojo";
    std::cout << text.size() << '\n';
    std::cout << text[0] << '\n';
    std::cout << text[text.size() - 1] << '\n';
    text[0] = 'M';
    std::cout << text << '\n';
    return 0;
}
```

Predict before you run: which word comes out at the end?

A single character goes between single quotes, `'M'`. A text goes between double quotes, `"M"`. They are not the same: the first is a `char` and the second a `std::string`.

## Walking through a text

With a range-based for you visit each character. That way you can count or search.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string text = "banana split";
    int count = 0;
    for (char c : text) {
        if (c == 'a') {
            count++;
        }
    }
    std::cout << count << '\n';
    return 0;
}
```

Predict before you run: how many `a` does it count?

If you need the position, use the `for` with an index, just like with a vector: `for (int i = 0; i < text.size(); i++)`.

## Joining and comparing

The `+` operator **concatenates**, which means it glues two texts into a new one. `+=` adds to the end of the one you already have. `==` checks whether two texts are equal, letter by letter.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string first = "Ada";
    std::string last = "Lovelace";
    std::string full = first + " " + last;
    std::cout << full << '\n';
    std::string stars = "";
    for (int i = 0; i < 3; i++) {
        stars += "*";
    }
    std::cout << stars << '\n';
    std::cout << (first == "ada") << '\n';
    return 0;
}
```

Predict before you run: is the last line 1 or 0? Look at the capital letter.

Case matters: `"Ada"` and `"ada"` are different texts.

## substr: cutting out a piece

`text.substr(pos, len)` returns a new text with up to `len` characters starting at position `pos`. If you leave out `len`, it goes to the end.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string date = "2026-12-03";
    std::cout << date.substr(0, 4) << '\n';
    std::cout << date.substr(5, 2) << '\n';
    std::cout << date.substr(8) << '\n';
    return 0;
}
```

Predict before you run: which three pieces come out?

The original text doesn't change: `substr` makes a copy of the piece.

## find: searching inside a text

`text.find(what)` returns the position where the first appearance of `what` starts. If it isn't there, it returns a special value called `std::string::npos`, which means "not found". Here `auto` lets the compiler choose the type that `find` returns.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string email = "ana@dojo.dev";
    auto at = email.find('@');
    if (at == std::string::npos) {
        std::cout << "not found" << '\n';
        return 0;
    }
    std::cout << at << '\n';
    std::cout << email.substr(0, at) << '\n';
    std::cout << email.substr(at + 1) << '\n';
    if (email.find("xyz") == std::string::npos) {
        std::cout << "not found" << '\n';
    }
    return 0;
}
```

Predict before you run: at which position is the `@`?

`find` and `substr` together are the usual way to split a text: you look for the separator and cut on each side. Always compare with `std::string::npos` before using the position, in case the separator is missing.

## Common errors

Comparing a character with a text in double quotes:

```text
main.cpp:6:14: error: ISO C++ forbids comparison between pointer and integer [-fpermissive]
    6 |     if (s[0] == "h") {
```

`s[0]` is a `char` and `"h"` is a text. The message talks about pointers because that is how C++ sees double quotes inside. Fix: use single quotes, `s[0] == 'h'`.

Cutting from a position that doesn't exist:

```text
terminate called after throwing an instance of 'std::out_of_range'
  what():  basic_string::substr: __pos (which is 10) > this->size() (which is 5)
```

You asked to start at position 10 of a 5-character text. The program compiles, but stops when it runs. Fix: check the position with `size()`, or with `npos` if it comes from `find`.

Reading a sentence with `std::cin >>`: only the first word arrives. To read the whole line, use `std::getline`, as you saw in unit 3.

## New words

- **Character**: a single letter, digit or symbol, of type `char`. Example: `'a'`.
- **Concatenate**: join texts with `+`. Example: `first + " " + last`.
- **`substr`**: copies a piece of the text. Example: `date.substr(0, 4)`.
- **`find`**: returns the position of what you are looking for. Example: `email.find('@')`.
- **`std::string::npos`**: the value `find` returns when it finds nothing.
