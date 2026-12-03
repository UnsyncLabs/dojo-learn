<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Reading input

A program that always prints the same thing is not very useful. With **input**, the same program works with different data every time. In Java the simplest way to read it is `Scanner`.

## Setting up the Scanner

To read you need three things: an `import` line at the very top, creating the `Scanner`, and asking it for data.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int age = in.nextInt();
        System.out.println(age + 1);
    }
}
```

This example needs input: type `18` in the input box.

Predict before you run: which number comes out?

- `import java.util.Scanner;` tells Java where `Scanner` lives. An **import** brings in a tool from Java's library.
- `Scanner in = new Scanner(System.in);` creates a reader called `in` connected to the input (`System.in`). Treat it as part of the mold: what `new` and objects are you will see in unit 9.
- `in.nextInt()` reads the next whole number.

## Reading numbers

`nextInt()` reads an `int` and `nextDouble()` reads a `double` (write decimals with a dot, like `2.5`). Both skip any spaces and line breaks in front, so it doesn't matter whether the numbers come on the same line or on different lines.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int quantity = in.nextInt();
        double price = in.nextDouble();
        System.out.println(quantity * price);
    }
}
```

This example needs input: type `3 2.5` on a single line.

Predict before you run: what does it print? Does anything change if you put `3` and `2.5` on two lines?

## Reading text: next and nextLine

- `next()` reads a single **word**: it stops at the first space.
- `nextLine()` reads the **whole line**, spaces included, up to the line break.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        String first = in.next();
        String rest = in.nextLine();
        System.out.println(first);
        System.out.println(rest);
    }
}
```

This example needs input: type `Ana Maria Lopez` on one line.

Predict before you run: what does `first` hold? And `rest`? Look at the space at the start.

If the data may contain spaces, like a full name, use `nextLine()`.

## The nextLine trap after nextInt

This is the most common mix-up with `Scanner`. When you type `20` and press Enter, the input holds `20` and a line break. `nextInt()` takes the `20` but **leaves the line break** unread. The next `nextLine()` reads what is left of that line: nothing. It returns an empty text.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int age = in.nextInt();
        String name = in.nextLine();
        System.out.println("[" + name + "] " + age);
    }
}
```

This example needs input: type `20` on the first line and `Ana Lopez` on the second.

Predict before you run: what is between the brackets?

The fix is to spend one extra `nextLine()` right after `nextInt()`, to finish that line:

```java
int age = in.nextInt();
in.nextLine();               // finish the line of the number
String name = in.nextLine(); // now this reads Ana Lopez
```

## Common errors

Forgetting the `import`:

```
Main.java:3: error: cannot find symbol
        Scanner in = new Scanner(System.in);
        ^
  symbol:   class Scanner
  location: class Main
```

Java does not know what `Scanner` is. Add `import java.util.Scanner;` on the first line.

Typing text when the program expects a number:

```
Exception in thread "main" java.util.InputMismatchException
	at java.base/java.util.Scanner.nextInt(Scanner.java:2221)
	at Main.main(Main.java:6)
```

`nextInt()` found something that is not a whole number. The line you care about is the one with `Main.java:6`: that is where the read was.

Reading more data than there is:

```
Exception in thread "main" java.util.NoSuchElementException
	at Main.main(Main.java:6)
```

The program asked for a value, but the input had already run out. Check how many reads you do and how many lines are in the input box.

## New words

- **Input**: the data the program reads while it runs.
- **import**: a line that brings in a tool from Java's library, such as `Scanner`.
- **Scanner**: the reader we use for input.
- **nextInt / nextDouble**: read the next whole or decimal number.
- **next**: reads one word.
- **nextLine**: reads the rest of the current line, spaces included.
- **Line break**: the invisible character added when you press Enter.
