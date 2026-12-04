<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Exceptions

You have already seen programs crash while running: `ArithmeticException` when dividing by zero, `ArrayIndexOutOfBoundsException` with one index too many. Each of those warnings is an **exception**: an object that Java **throws** when something goes wrong and that, if nobody catches it, stops the program. In this unit you learn to catch them so the program carries on.

## Integer.parseInt: from text to number

Input often arrives as text and you need a number. `Integer.parseInt(text)` turns a `String` into an `int`. If the text is not a whole number, it throws a `NumberFormatException`.

```java run
public class Main {
    public static void main(String[] args) {
        int a = Integer.parseInt("42");
        System.out.println(a + 1);
        int b = Integer.parseInt("12a");
        System.out.println(b);
        System.out.println("end");
    }
}
```

Predict before you run: does `end` get printed?

The program prints `43` first. The `"12a"` line throws an exception before the program reaches `end`. Java stops and shows the error. For `double` there is `Double.parseDouble`, which works the same way.

## try and catch: catching the exception

Put the code that may fail inside `try`. Right after it, a `catch` says which exception you catch and what to do if it arrives.

```java run
public class Main {
    public static void main(String[] args) {
        String[] inputs = {"10", "abc", "-3", "4.5"};
        for (String s : inputs) {
            try {
                int n = Integer.parseInt(s);
                System.out.println(n * 2);
            } catch (NumberFormatException e) {
                System.out.println(s + " is not a whole number");
            }
        }
        System.out.println("end");
    }
}
```

Predict before you run: how many lines say `is not a whole number`?

- If everything inside `try` goes well, the `catch` is skipped.
- If a line in the `try` throws the exception, the rest of the `try` is skipped and the `catch` runs. Then the program **carries on** after the block.
- `e` is the caught exception. `e.getMessage()` gives you its message.

## Validating input

With `try` and `catch` you can check what the user types instead of letting the program crash. Read the whole line as text with `nextLine()` and convert it yourself. When your program really reads input, the pattern is this:

```java
String line = in.nextLine().trim();
try {
    int age = Integer.parseInt(line);
    System.out.println("ok " + age);
} catch (NumberFormatException e) {
    System.out.println("not a number");
}
```

`trim()` removes the spaces on the sides, because `parseInt(" 5")` fails too. Besides checking that it is a number, sometimes you must check that it makes sense: an age of -4 is a number, but it isn't valid. You decide that with an `if`.

## throw: throwing your own exception

A method can also throw an exception to say it was given data it can't use. You write `throw new` and the exception type, with a message. `IllegalArgumentException` is the one used for "invalid argument".

```java run
public class Main {
    static int checkAge(int age) {
        if (age < 0 || age > 130) {
            throw new IllegalArgumentException("out of range");
        }
        return age;
    }

    public static void main(String[] args) {
        int[] ages = {20, -4, 130};
        for (int a : ages) {
            try {
                System.out.println("ok " + checkAge(a));
            } catch (IllegalArgumentException e) {
                System.out.println("error: " + e.getMessage());
            }
        }
    }
}
```

Predict before you run: which age produces the error line?

`throw` ends the method on the spot, like `return`, but instead of giving back a value it throws the exception to whoever called it. That `catch` receives it with the message you wrote.

## Common errors

The exception nobody catches:

```
Exception in thread "main" java.lang.NumberFormatException: For input string: "12a"
	at Main.main(Main.java:5)
```

`For input string: "12a"` tells you the exact text that couldn't be converted. It is line 5 of the first example in this lesson. Find the `Main.java:5` line and wrap that conversion in `try` and `catch`.

Using outside the `try` a variable created inside it:

```
Main.java:8: error: cannot find symbol
        System.out.println(n);
                           ^
  symbol:   variable n
  location: class Main
```

A variable declared between the braces of the `try` only exists in there. Use it inside the `try`, or declare it before the `try` with a starting value: `int n = 0;`.

Catching the wrong exception: if you write `catch (ArithmeticException e)` around a `parseInt`, that `catch` doesn't catch the `NumberFormatException` and the program crashes anyway. The `catch` type must match the exception that is thrown.

## New words

- **Exception**: an object Java throws when something fails while the program runs.
- **Throw**: produce an exception; with `throw` you do it yourself.
- **try**: the block with the code that may fail.
- **catch**: the block that catches one type of exception and decides what to do.
- **Integer.parseInt**: turns a text into an `int`.
- **NumberFormatException**: thrown by `parseInt` when the text is not a whole number.
- **IllegalArgumentException**: an exception to report invalid data.
- **getMessage()**: returns an exception's message.
