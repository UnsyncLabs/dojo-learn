<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Decisions

So far your programs always did the same thing, line after line. With `if` the program chooses which path to follow based on the data.

## if: do something only when it holds

A **condition** is a question that gives `true` or `false`, like `temperature > 30`. `if` runs the block between braces only when the condition is true. A **block** is a group of statements between `{ }`.

```cpp run
#include <iostream>

int main() {
    int temperature = 34;
    if (temperature > 30) {
        std::cout << "hot" << '\n';
    }
    std::cout << "done" << '\n';
    return 0;
}
```

Predict before you run: what comes out? And if you change 34 to 20?

The condition always goes in parentheses. `done` always comes out, because it is outside the block.

## Comparisons

| Operator | Question | True example |
|---|---|---|
| `==` | equal? | `3 == 3` |
| `!=` | different? | `3 != 4` |
| `<` / `>` | less? / greater? | `2 < 5` |
| `<=` / `>=` | less or equal? / greater or equal? | `5 >= 5` |

Careful: `==` compares and `=` assigns. They are different things. You can also compare `std::string` values with `==`, for example `answer == "yes"`.

## else and else if: several paths

`else` is the "otherwise" path. `else if` adds another question. C++ checks the conditions from top to bottom and runs **only the first** block whose condition is true. If none is, it runs the `else`, if there is one.

```cpp run
#include <iostream>

int main() {
    int score = 75;
    if (score >= 90) {
        std::cout << "A" << '\n';
    } else if (score >= 70) {
        std::cout << "B" << '\n';
    } else if (score >= 50) {
        std::cout << "C" << '\n';
    } else {
        std::cout << "F" << '\n';
    }
    return 0;
}
```

Predict before you run: 75 meets `score >= 70` and also `score >= 50`. How many letters come out?

Only `B` comes out. As soon as one path holds, the rest are skipped. That is why order matters: put the strictest condition first.

## Combining conditions: &&, || and !

- `&&` (and): true if **both** parts are true.
- `||` (or): true if **at least one** part is true.
- `!` (not): flips the condition.

```cpp run
#include <iostream>

int main() {
    int age = 16;
    bool withAdult = true;
    if (age >= 13 && age <= 19) {
        std::cout << "teen" << '\n';
    }
    if (age >= 18 || withAdult) {
        std::cout << "can enter" << '\n';
    }
    if (!withAdult) {
        std::cout << "alone" << '\n';
    }
    return 0;
}
```

Predict before you run: which of the three lines come out?

To ask "is it between 13 and 19?" write two comparisons joined with `&&`. In maths you write `13 <= age <= 19`, but in C++ that does not work as you expect (see below).

## Even or odd with %

A very common use: `n % 2 == 0` is true when `n` is even, because the remainder of dividing by 2 is 0.

```cpp run
#include <iostream>

int main() {
    int n = 7;
    if (n % 2 == 0) {
        std::cout << "even" << '\n';
    } else {
        std::cout << "odd" << '\n';
    }
    return 0;
}
```

Predict before you run: what comes out with 7? And with 0?

## Common errors

A `;` right after the `if`:

```cpp
if (age >= 18);
{
    std::cout << "adult\n";
}
else {
```

```text
main.cpp:9:5: error: 'else' without a previous 'if'
```

The `;` ends the `if` right there, with an empty body. The block below is left on its own and the `else` no longer has an `if`. Fix: remove the `;` after the parenthesis.

Writing `=` instead of `==`: `if (x = 5)` compiles, but it **stores** 5 in `x` and the condition is always true. Dojo shows no warning. On your own computer, with `g++ -Wall`, you would see:

```text
warning: suggest parentheses around assignment used as truth value [-Wparentheses]
```

"Warning: you are using an assignment as a condition". Fix: write `==`.

Chaining comparisons: `if (1 < x < 5)` compiles and is true even with `x = 7`. C++ works out `1 < x` (gives `true`, which counts as 1) and then `1 < 5`. With `-Wall` it warns: `comparisons like 'X<=Y<=Z' do not have their mathematical meaning`. Fix: `1 < x && x < 5`.

## New words

- **Condition**: a question that gives `true` or `false`. Example: `score >= 90`.
- **Block**: statements between braces `{ }`.
- **`if` / `else if` / `else`**: choosing a path based on conditions.
- **Comparison operator**: `==`, `!=`, `<`, `>`, `<=`, `>=`.
- **`&&`**: and. **`||`**: or. **`!`**: not.
- **Warning**: a compiler message that does not stop compilation but points at something suspicious.
- **Even / odd**: `n % 2 == 0` / `n % 2 != 0`.
