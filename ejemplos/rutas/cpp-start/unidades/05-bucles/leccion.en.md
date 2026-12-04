<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Loops

Imagine printing the numbers from 1 to 1000 with a thousand lines of `std::cout`. A **loop** repeats a block of statements as many times as needed. Each repetition is called an **iteration**.

## while: repeat while it holds

`while` works like an `if` that repeats: it checks the condition, runs the block and checks again. It stops when the condition is false.

```cpp run
#include <iostream>

int main() {
    int count = 3;
    while (count > 0) {
        std::cout << count << '\n';
        count = count - 1;
    }
    std::cout << "go" << '\n';
    return 0;
}
```

Predict before you run: which numbers come out, and in what order? Does 0 come out?

Something inside the block has to change the condition. Here, `count = count - 1` moves it closer to false on every pass. Without that line the loop would never end.

## Short forms: ++, -- and +=

Changing a variable inside a loop is so common that there are shortcuts:

- `count++` is the same as `count = count + 1`.
- `count--` is the same as `count = count - 1`.
- `total += 5` is the same as `total = total + 5`. There are also `-=`, `*=` and `/=`.

## for: repeat a known number of times

When you know how many passes you want, `for` puts the three pieces on one line: start; condition; step.

```cpp run
#include <iostream>

int main() {
    for (int i = 1; i <= 5; i++) {
        std::cout << i << " ";
    }
    std::cout << '\n';
    return 0;
}
```

Predict before you run: does 5 come out? And if you change `<=` to `<`?

Read it like this: "start with `i` at 1; while `i <= 5`, run the block; after each pass, add 1 to `i`". The variable `i` only exists inside the `for`.

## Counters

A **counter** is a variable that starts at 0 and adds 1 every time something happens. It answers "how many...?".

```cpp run
#include <iostream>

int main() {
    int multiples = 0;
    for (int i = 1; i <= 20; i++) {
        if (i % 3 == 0) {
            multiples++;
        }
    }
    std::cout << multiples << '\n';
    return 0;
}
```

Predict before you run: how many multiples of 3 are there between 1 and 20?

Notice where each thing goes: the counter is created **before** the loop (otherwise it would go back to 0 on every pass) and printed **after** it (otherwise it would come out many times).

## Accumulators

An **accumulator** is similar, but instead of adding 1 it adds a value. It is for totals.

This example **needs input**: first how many numbers are coming and then the numbers. Try `3`, `10`, `20` and `5`, one per line.

```cpp run
#include <iostream>

int main() {
    int n;
    std::cin >> n;
    int total = 0;
    for (int i = 0; i < n; i++) {
        int value;
        std::cin >> value;
        total += value;
    }
    std::cout << total << '\n';
    return 0;
}
```

Predict before you run: what is `total` at the end? And if the first number is `0`?

`for (int i = 0; i < n; i++)` makes exactly `n` passes: it starts at 0 and stops before reaching `n`. It is the most common way to say "repeat n times" in C++.

## Reading until a stop value

Sometimes you don't know how many values will arrive, but you do know which one marks the end. That value is called a **sentinel**. Read once before the loop and read again at the end of each pass.

```cpp
int value;
std::cin >> value;
while (value != 0) {
    // use value
    std::cin >> value;
}
```

## Common errors

Infinite loop: if the condition never becomes false, the program never ends. The compiler gives no message. Dojo stops the run and shows:

```text
⏱ time limit exceeded. Is there an infinite loop?
```

Check that something inside the block moves the condition towards false (for example, that `count--` is not missing).

Using the `for` variable outside it:

```text
main.cpp:7:18: error: 'i' was not declared in this scope
```

`i` only exists inside the `for`. If you need the value afterwards, create the variable before the loop.

One pass too many or too few: `i <= n` with `i = 0` makes `n + 1` passes. There is no message, but the result is wrong. Pick `i = 0; i < n` or `i = 1; i <= n`, and don't mix them.

A `;` after the parenthesis, `for (int i = 0; i < 3; i++);`, makes the loop repeat "nothing", and the block below runs only once.

## New words

- **Loop**: a block that repeats. Example: `while`, `for`.
- **Iteration**: one pass of the loop.
- **`++` / `--`**: add / subtract 1. Example: `i++`.
- **`+=`**: add to what is already there. Example: `total += value;`.
- **Counter**: a variable that counts how many times something happens.
- **Accumulator**: a variable that keeps adding values to build a total.
- **Sentinel**: a special value that marks the end of the data. Example: `0`.
- **Infinite loop**: a loop whose condition never becomes false.
