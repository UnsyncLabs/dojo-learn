<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Methods

As a program grows, `main` fills up with lines and becomes hard to read. A **method** is a named piece of code that you can use (or **call**) as many times as you like. Other languages call them functions.

## Your first method

A method is written **inside** the `Main` class but **outside** `main`. To run it, write its name followed by parentheses.

```java run
public class Main {
    static void line() {
        System.out.println("----------");
    }

    public static void main(String[] args) {
        line();
        System.out.println("Report");
        line();
    }
}
```

Predict before you run: how many lines of dashes come out?

- `static` is needed because `main` is `static` too: a `static` method can only call other `static` methods directly. What it really means you will see in unit 9, when you create your own classes. For now, put `static` on all your methods.
- `void` means the method does not give back any value; it just does something.
- `line` is the name. The empty parentheses mean it takes no data.

## Parameters: giving the method data

A **parameter** is a variable the method receives when it is called. You declare it between the parentheses with its type and its name. The value you pass when calling is called an **argument**.

```java run
public class Main {
    static void greet(String name, int times) {
        for (int i = 0; i < times; i++) {
            System.out.println("Hi " + name);
        }
    }

    public static void main(String[] args) {
        greet("Ana", 2);
        greet("Leo", 1);
    }
}
```

Predict before you run: how many lines come out in total?

Arguments are matched by **order**: the first goes to the first parameter and the second to the second. They must match in number and in type.

## return: giving back a result

Often you want the method to work something out and hand it to you. Instead of `void`, you write the type of the result, and inside you use `return` with the value. `return` ends the method right there.

```java run
public class Main {
    static int square(int n) {
        return n * n;
    }

    public static void main(String[] args) {
        int a = square(4);
        System.out.println(a);
        System.out.println(square(3) + square(2));
    }
}
```

Predict before you run: which two numbers come out?

The call `square(4)` is replaced by what it returns, `16`. That is why you can store it in a variable or use it inside a calculation.

## Methods that decide

A method can return a `boolean`. That way a complicated question gets a name that is easy to read.

```java run
public class Main {
    static boolean isAdult(int age) {
        if (age >= 18) {
            return true;
        }
        return false;
    }

    public static void main(String[] args) {
        System.out.println(isAdult(20));
        System.out.println(isAdult(15));
        if (isAdult(18)) {
            System.out.println("can vote");
        }
    }
}
```

Predict before you run: which three lines come out?

A method can have several `return` statements. The first one that runs is the one that counts.

## The mold, again

Now you can read almost all of the mold: `public static void main(String[] args)` is a method called `main`, `static`, that returns nothing (`void`) and takes one parameter, `args`. The type `String[]` is an array, which you will see in unit 7, and `public` is explained with classes in unit 9.

## Common errors

Forgetting `return` on some path:

```
Main.java:6: error: missing return statement
    }
    ^
```

If the method promises an `int`, every path must end in `return`. Here the `if` did not cover the other case.

Calling with the wrong arguments:

```
Main.java:6: error: method add in class Main cannot be applied to given types;
        System.out.println(add(3));
                           ^
  required: int,int
  found:    int
  reason: actual and formal argument lists differ in length
```

`required` says what the method asks for (two `int` values) and `found` what you gave it (one).

Forgetting `static`:

```
Main.java:6: error: non-static method greet() cannot be referenced from a static context
        greet();
        ^
```

Add `static` before the method's type.

Writing a method inside `main`:

```
Main.java:3: error: illegal start of expression
        static int twice(int x) {
        ^
```

Methods sit side by side inside the class, never one inside another.

## New words

- **Method**: a named block of code that can be called.
- **Call**: run a method by writing its name and parentheses.
- **Parameter**: a variable the method receives, declared between the parentheses.
- **Argument**: the value you pass when calling the method.
- **return**: ends the method and hands back a result.
- **void**: the method returns nothing.
- **static**: for now, the word all our methods carry; explained in unit 9.
