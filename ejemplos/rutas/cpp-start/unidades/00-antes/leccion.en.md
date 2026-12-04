<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Before you code

This unit is for you if you have never written code. You don't need to know anything yet. By the end you will know what a program is, what the compiler does, how to read an error message and how to practice in Dojo.

## A program is a recipe

A **program** is a list of instructions the computer follows in order, from top to bottom. It is like a cooking recipe, with one difference: the computer follows it literally. It does not guess what you meant. If you misspell "Hello", it prints the misspelling.

This is a complete C++ program:

```cpp run
#include <iostream>

int main() {
    std::cout << "Hello" << '\n';
    std::cout << "Dojo" << '\n';
    return 0;
}
```

Predict before you run: which word comes out first? How many lines will you see?

Most of what you see is the **mold**: the lines we always write around our code. `#include <iostream>`, `int main() {`, `return 0;` and the closing brace `}` make up that mold. You will understand it properly in unit 1. For now, look only at the lines in the middle: each one writes a word on the screen.

## The compiler translates your recipe

The computer does not understand C++ directly. It needs a **compiler**: a program that reads your code and translates it into machine instructions. For example, `g++` is a C++ compiler.

This happens in two steps:

1. **Compile**: the compiler checks all the code. If it finds something it does not understand, it stops and tells you where the problem is. The program never runs.
2. **Run**: if everything is fine, the translated program starts and does what the recipe says.

In Dojo both steps happen on their own when you press **▶ Run**.

## Output and input

**Output** is what the program shows on the screen. In C++ you write it with `std::cout`, for example `std::cout << "Hello";`.

**Input** is what the program receives from outside, like a number a person types. In C++ you read it with `std::cin`:

```cpp run
#include <iostream>

int main() {
    int number;
    std::cin >> number;
    std::cout << number << '\n';
    return 0;
}
```

This program needs input. In Dojo, type a number in the input box before you press ▶ Run, for example `7`. If you leave it empty, no number arrives and you get a meaningless value, because the box was never filled.

Predict before you run: if you type `7` as input, what appears on the screen?

`int number;` creates a box named `number` that holds a whole number. `std::cin >> number;` fills that box with what arrives as input. You will see this slowly in units 2 and 3.

## What an error is and how to read it

A **compile error** is a message from the compiler that says "there is something here I don't understand". It is not a failure: it is a clue with an exact address. Look at this code with a mistake: the semicolon at the end of line 4 is missing.

```cpp
#include <iostream>

int main() {
    std::cout << "Hello" << '\n'
    return 0;
}
```

The compiler answers with this:

```text
main.cpp: In function 'int main()':
main.cpp:4:33: error: expected ';' before 'return'
    4 |     std::cout << "Hello" << '\n'
      |                                 ^
      |                                 ;
    5 |     return 0;
```

Read it line by line:

- `In function 'int main()'`: the problem is inside `main`.
- `main.cpp:4:33`: file `main.cpp`, line **4**, column 33. Go to that line.
- `error: expected ';' before 'return'`: "I expected a `;` before `return`". This is the important sentence.
- The lines with `|` copy your code, and an arrow `^` marks the exact spot. Below it, the compiler even suggests the missing `;`.

Fix: add `;` at the end of line 4 and press ▶ Run again.

Two tips: always read the **first** error, because one mistake sometimes causes several more messages. And look at the line before, too, because the mistake is often just above where the compiler complains.

## How to use Dojo

Every unit follows the same path:

1. **Read** the lesson calmly. One idea per section.
2. **Run** the examples. Before you press ▶ Run, make the prediction the lesson asks for. Then compare. If you were wrong, that is where you learn the most.
3. **Change** the example with **Try in the practice desk**: change a text or a number and see what happens.
4. **Practice** with the challenges. Each challenge comes with starter code that has numbered steps in comments, like `// 1. Read the number`. Write your code below them.
5. If you get stuck, ask for a **Hint**. There are three, each more specific than the last. None of them gives away the solution.

When you press ▶ Run on a challenge, Dojo tests your program with several inputs and compares your output with the expected one, character by character. One extra space or a different capital letter counts as a difference.

## Common errors

- `error: expected ';' before ...`: a semicolon is missing at the end of the previous line. Add it.
- `error: 'cout' was not declared in this scope; did you mean 'std::cout'?`: you wrote `cout` without `std::`. Write `std::cout`, just as the message suggests.
- `error: missing terminating " character`: you opened quotes and never closed them. Every text needs quotes at the start and at the end.

## New words

- **Program**: a list of instructions the computer follows in order. Example: the recipe above that prints "Hello".
- **Compiler**: a program that translates your code into machine instructions. Example: `g++`.
- **Compile**: check and translate the code before running it.
- **Run**: start the program.
- **Output**: what the program shows. Example: `std::cout << "Hello";`.
- **Input**: what the program receives. Example: `std::cin >> number;`.
- **Compile error**: a message that says which line the compiler does not understand. Example: `expected ';'`.
- **Mold**: the lines we always write around the code (`#include`, `int main()`). Explained in unit 1.
