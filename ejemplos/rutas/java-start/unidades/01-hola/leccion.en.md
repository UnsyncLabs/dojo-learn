<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Your first program

In this unit you learn to write text to the console. The **console** is the area where whatever your program prints appears. It is the tool you will use in every challenge to see what your code does.

## The mold

Every program in this route starts the same way:

```java run
public class Main {
    public static void main(String[] args) {
        System.out.println("Hi");
    }
}
```

Predict before you run: how many lines will appear in the console?

This is the mold we always write. You don't need to understand all of it yet, but you should know what each piece is:

- `public class Main { ... }` is the box that holds your program. In Java all code lives inside a **class**, and in Dojo the class is always called `Main`. Classes are explained in unit 9.
- `public static void main(String[] args) { ... }` is the front door. Java starts running at the first line inside `main` and goes down from there. The word `static` and the idea of a method are explained in unit 6.
- The braces `{` and `}` mark where each block starts and ends. Every `{` needs its `}`.

Your code goes inside `main`. You copy the rest as it is.

## println writes a line

`System.out.println(...)` writes whatever you put between the parentheses and then jumps to the next line. Text goes between double quotes. Text in quotes is called a **string**. The quotes are not printed. Every instruction ends with `;`.

```java run
public class Main {
    public static void main(String[] args) {
        System.out.println("Ticket");
        System.out.println("Row 5");
        System.out.println();
        System.out.println("Seat 12");
    }
}
```

Predict before you run: what does `System.out.println()` with nothing inside do? How many lines does the output take?

## print stays on the same line

`System.out.print(...)` writes the text but does **not** jump to a new line. Whatever you print next appears right after it, with no space.

```java run
public class Main {
    public static void main(String[] args) {
        System.out.print("Loading");
        System.out.print("...");
        System.out.println("done");
        System.out.println("Ready");
    }
}
```

Predict before you run: on which line does `done` appear? And `Ready`?

## Special characters

Some characters cannot be written directly inside a string. For them you use an **escape sequence**: a backslash `\` followed by another character.

- `\"` prints a double quote.
- `\\` prints a backslash.
- `\n` starts a new line in the middle of the text.

```java run
public class Main {
    public static void main(String[] args) {
        System.out.println("She said \"hi\"");
        System.out.println("C:\\dojo");
        System.out.println("one\ntwo");
    }
}
```

Predict before you run: how many backslashes will you see on the second line? On how many lines do `one` and `two` appear?

## Comments

A **comment** is a note for people. Java ignores it when compiling. `//` turns the rest of the line into a comment. `/* ... */` can span several lines.

```java run
public class Main {
    public static void main(String[] args) {
        // This line is ignored
        System.out.println("A"); // a note after the code
        /* This block
           is ignored too */
        // System.out.println("B");
        System.out.println("C");
    }
}
```

Predict before you run: is `B` printed?

Commenting out a line is a handy trick: you switch it off without deleting it.

## Common errors

If you change the class name, for example to `public class Hello`, Java complains:

```
Main.java:1: error: class Hello is public, should be declared in a file named Hello.java
public class Hello {
       ^
```

It means the name of the public class must match the file name. In Dojo the file is `Main.java`, so the class is called `Main`.

If you forget to close a brace:

```
Main.java:5: error: reached end of file while parsing
}
 ^
```

The compiler reached the end of the file while it still expected more code. Count your `{` and your `}`: there must be the same number of each.

If you write `System.out.printn("Hi");`:

```
Main.java:3: error: cannot find symbol
        System.out.printn("Hi");
                  ^
  symbol:   method printn(String)
```

`cannot find symbol` means "I don't know that name". Check the spelling letter by letter.

## New words

- **Console**: the area where your program's output appears.
- **Class**: the box that holds code in Java. Ours is called `Main`.
- **main**: the point where Java starts running.
- **String**: text between double quotes, such as `"Hi"`.
- **println / print**: write text; `println` jumps to a new line at the end and `print` does not.
- **Escape sequence**: `\` followed by a character, such as `\n` or `\"`.
- **Comment**: a note Java ignores, written with `//` or `/* ... */`.
