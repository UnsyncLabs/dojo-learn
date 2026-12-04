<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Functions

As a program grows, you repeat pieces of code. A **function** is a named piece of code: you write it once and use it as many times as you like. You already know one: `main`.

## Defining and calling a function

**Defining** a function means writing its name and its block. **Calling** the function means using it: you write its name with parentheses, and C++ jumps to its block, runs it and comes back.

```cpp run
#include <iostream>

void printLine() {
    std::cout << "----------" << '\n';
}

int main() {
    printLine();
    std::cout << "Title" << '\n';
    printLine();
    return 0;
}
```

Predict before you run: how many lines of hyphens come out?

`void` means the function gives nothing back: it just does something. The function goes **before** `main`, because C++ reads the file from top to bottom and has to know the name before you use it.

## Parameters: passing data to the function

A **parameter** is a variable the function receives when it is called. It is declared inside the parentheses, with its type. The value you put in the call is called an **argument**.

```cpp run
#include <iostream>

void printRow(int size) {
    for (int i = 0; i < size; i++) {
        std::cout << "*";
    }
    std::cout << '\n';
}

int main() {
    printRow(3);
    printRow(1);
    printRow(5);
    return 0;
}
```

Predict before you run: how many asterisks does each line have?

On each call, `size` takes the value of the argument: first 3, then 1, then 5. If there are several parameters, they are separated by commas, and the arguments are matched in the same order.

## return: giving back a result

A function can calculate a value and **return** it with `return`. The type in front of the name says what it returns: `int`, `double`, `bool`, `std::string`...

```cpp run
#include <iostream>

int square(int n) {
    return n * n;
}

double average(int a, int b) {
    return (a + b) / 2.0;
}

int main() {
    int s = square(4);
    std::cout << s << '\n';
    std::cout << square(3) + square(2) << '\n';
    std::cout << average(7, 8) << '\n';
    return 0;
}
```

Predict before you run: which three values come out?

The call `square(4)` is replaced by what it returns, `16`. That is why you can store it in a variable, print it or use it in a calculation. `return` also ends the function right away: anything below it does not run.

## Returning a bool

Functions that answer "yes or no" return `bool` and can be used directly in an `if`.

```cpp run
#include <iostream>

bool isEven(int n) {
    return n % 2 == 0;
}

int main() {
    for (int i = 1; i <= 4; i++) {
        if (isEven(i)) {
            std::cout << i << " even" << '\n';
        } else {
            std::cout << i << " odd" << '\n';
        }
    }
    return 0;
}
```

Predict before you run: which word goes with each number?

## The mold, at last

Now you understand `int main()`: it is a function called `main` that takes no parameters and returns an `int`. The system calls it when the program starts, and `return 0;` hands back a 0 that means "all good".

## Print or return

A function that prints shows something on the screen, but it does not give you the value to keep calculating with. One that returns gives you the value, and you decide what to do with it. Rule of thumb: calculations return, and `main` prints.

## Common errors

Calling a function defined **after** `main`:

```text
main.cpp:4:18: error: 'square' was not declared in this scope
```

C++ does not know it yet at that point. Fix: move the function above `main`.

Passing fewer arguments than it asks for:

```text
main.cpp:8:21: error: too few arguments to function 'int add(int, int)'
main.cpp:3:5: note: declared here
```

`add` asks for two `int` values and you gave it one. The note points to where it is defined so you can see which parameters it expects.

Using the result of a `void` function:

```text
main.cpp:8:18: error: void value not ignored as it ought to be
```

The function gives nothing back, so you cannot store it in a variable. Change `void` to the right type and add `return`.

Forgetting `return` in a function that should return something: it compiles, but the value that comes out makes no sense. Dojo does not warn you. With `g++ -Wall` you would see `warning: control reaches end of non-void function`. Fix: make sure every path ends with `return`.

## New words

- **Function**: a named piece of code you can call. Example: `square`.
- **Define**: write the function with its type, name, parameters and block.
- **Call**: use the function. Example: `square(4)`.
- **Parameter**: a variable the function receives. Example: `int n`.
- **Argument**: the value you pass in the call. Example: the `4` in `square(4)`.
- **`return`**: gives back a value and ends the function.
- **`void`**: the function returns nothing.
- **Return type**: the type in front of the name. Example: `int` in `int square(int n)`.
