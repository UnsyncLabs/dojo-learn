<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Before you code

This unit is for you if you have never written code. You don't need to know anything in advance. By the end you will know what a program is, what happens when you press run, and what to do when an error shows up.

## A program is a recipe

A **program** is a list of instructions that the computer follows in order, from top to bottom. It is like a cooking recipe, with one big difference: the computer follows it literally. It does not guess what you meant. If you write "print Hello" with an extra letter, it prints that extra letter.

This is a complete Java program. It writes one line of text on the screen:

```java run
public class Main {
    public static void main(String[] args) {
        System.out.println("Hello, Dojo!");
    }
}
```

Predict before you run: what text will appear? Will the quotes appear too?

Almost everything you see there is the **mold**: the lines that wrap your code in every program of this route. Your instruction is the one in the middle, `System.out.println("Hello, Dojo!");`. In unit 1 you will see what each part of the mold means.

## What the compiler does

You write text that a person can read. The computer does not understand that text directly. Before running, a program called the **compiler** (in Java it is `javac`) reads all your code and translates it into a format the Java machine can run.

The compiler also checks your code. If it finds something that breaks Java's rules, it refuses to translate it and tells you where the problem is. That is a **compile error**: your program never gets to run.

In Dojo you don't call the compiler by hand. When you press run, Dojo compiles and, if everything is fine, runs.

## Output and input

**Output** is what your program writes on the screen. In Java you produce it with `System.out.println(...)`.

**Input** is what the program receives from outside while it runs, for example a number the user types. Dojo has an input box: each line you put there is a line the program can read.

This program reads a whole number and writes it back. It needs input: type `42` in the input box before you run it.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int number = in.nextInt();
        System.out.println(number);
    }
}
```

Predict before you run: if you change the input to `7`, what gets printed?

Don't worry about `Scanner` yet. You will study it in unit 3. For now it is enough to know that `in.nextInt()` reads the next number from the input.

## What an error is and how to read it

An **error** is a message that something is wrong. Making mistakes is normal: programmers with years of experience see errors every day. What matters is reading the message, because it almost always tells you where to look.

Look at this program. The semicolon at the end of the instruction is missing:

```java
public class Main {
    public static void main(String[] args) {
        System.out.println("Hi")
    }
}
```

The compiler answers this:

```
Main.java:3: error: ';' expected
        System.out.println("Hi")
                                ^
1 error
```

Read it line by line:

1. `Main.java:3` is the file and the line number. The problem is on line 3.
2. `error: ';' expected` is the description: the compiler expected a `;` and did not find it.
3. The next line copies your code.
4. The `^` points at the exact spot where the compiler noticed.
5. `1 error` is the total number of errors.

The fix is to add `;` where the `^` points. If there are several errors, always fix the first one and run again: sometimes one mistake causes several messages.

There are also errors that appear while the program runs, after it compiled. For example, if the program expects a number and you type `abc`, you will see `java.util.InputMismatchException`. Always look for the line that says `at Main.main(Main.java:6)`: the last number is the line of your code where it happened.

## How to use Dojo

Every unit follows the same path:

1. **Read** the lesson. It is short on purpose.
2. **Run** each example. Before you press run, make the prediction the text suggests. If you get it wrong, even better: that is where you learn.
3. **Change** the example. Touch a number or a text and run again.
4. **Practice** with the unit's challenges. Each challenge comes with starter code that has numbered steps in comments.
5. **Ask for a hint** if you get stuck. Hints go from small to bigger and never give you the whole solution.

Your output must match what the challenge asks for exactly: same words, same capital letters, same spaces. The computer compares letter by letter.

## Common errors

- Forgetting the `;` at the end of an instruction: `error: ';' expected`. Add it where the `^` points.
- Writing `system` in lowercase: `error: package system does not exist`. Java cares about capital letters; it is `System`.
- Forgetting to close the quotes: `error: unclosed string literal`. Every text starts and ends with `"`.

## New words

- **Program**: a list of instructions the computer follows in order.
- **Instruction**: one specific order, such as `System.out.println("Hi");`.
- **Compiler**: a program that checks your code and translates it so it can run. In Java it is `javac`.
- **Compile error**: a problem the compiler finds before running.
- **Output**: what the program writes on the screen.
- **Input**: the data the program reads while it runs.
- **Mold**: the fixed lines that wrap your code in every program.
