<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Variables and arithmetic

So far your program only repeated fixed texts. Now you are going to store data and do math with it.

## What a variable is

A **variable** is a named box where you keep a value. In Java every box has a **type**, which says what kind of value fits inside. You create one like this: type, name, `=`, value and `;`.

```java run
public class Main {
    public static void main(String[] args) {
        int apples = 12;
        System.out.println(apples);
        apples = 20;
        System.out.println(apples);
    }
}
```

Predict before you run: which two numbers come out?

The first line **declares** the variable (creates it) and gives it a value. Further down, `apples = 20;` gives it a new value; the old one is lost. You only write the type when you create it. To print the value, write the name without quotes.

## The basic types

- `int`: a whole number, such as `12`, `0` or `-7`.
- `double`: a number with decimals, such as `2.5`. Always written with a dot.
- `char`: a single character in single quotes, such as `'A'`.
- `boolean`: it can only be `true` or `false`.
- `String`: text in double quotes, such as `"Ana"`. It has a capital S.

```java run
public class Main {
    public static void main(String[] args) {
        int age = 19;
        double height = 1.75;
        char grade = 'B';
        boolean student = true;
        String name = "Ana";
        System.out.println(name + " " + age);
        System.out.println(height);
        System.out.println(grade);
        System.out.println(student);
    }
}
```

Predict before you run: what does the first line print? Is there a space between the name and the age?

With a `String`, the `+` sign **concatenates**: it joins texts. If one side is text, the number is turned into text and glued on.

## Math

Java uses `+`, `-`, `*` (multiply) and `/` (divide). Just like in math, `*` and `/` go before `+` and `-`. Parentheses change the order.

```java run
public class Main {
    public static void main(String[] args) {
        int price = 3;
        int quantity = 4;
        int total = price * quantity + 2;
        System.out.println(total);
        System.out.println(price * (quantity + 2));
        System.out.println("Total: " + total);
        System.out.println("Sum: " + price + quantity);
    }
}
```

Predict before you run: why doesn't the last line show `7`?

On the last line Java goes from left to right: first it joins `"Sum: "` with `3`, then that text with `4`. To add first, use parentheses: `"Sum: " + (price + quantity)`.

## Integer division and the remainder

When you divide two `int` values, the result is another `int`: Java **cuts off** the decimals, it does not round. The `%` operator gives the **remainder** of the division.

```java run
public class Main {
    public static void main(String[] args) {
        int minutes = 135;
        System.out.println(minutes / 60);
        System.out.println(minutes % 60);
        System.out.println(7 / 2);
        System.out.println(7.0 / 2);
    }
}
```

Predict before you run: what is `7 / 2`? And `7.0 / 2`?

`135 / 60` gives `2` hours and `135 % 60` gives `15` leftover minutes. If at least one of the numbers is a `double`, the division keeps decimals. To turn an `int` into a `double` in a calculation you can write `(double) total / 3`. That is called a **cast**.

## Changing a variable using its own value

`x = x + 1` takes the current value of `x`, adds 1 and stores it back in `x`. There are shortcuts: `x += 5` means `x = x + 5`, and `x++` adds 1.

```java run
public class Main {
    public static void main(String[] args) {
        int points = 10;
        points = points + 5;
        points += 3;
        points++;
        System.out.println(points);
    }
}
```

Predict before you run: how many points does it end with?

In this unit's challenges the starter code already reads the input for you with `Scanner`. You only calculate and print. In unit 3 you will learn to read it yourself.

## Common errors

Storing a decimal in an `int`:

```
Main.java:3: error: incompatible types: possible lossy conversion from double to int
        int price = 2.5;
                    ^
```

"Lossy" means information would be lost (the `.5`). Use `double` if the value has decimals.

Storing text in a number:

```
Main.java:3: error: incompatible types: String cannot be converted to int
        int age = "18";
                  ^
```

`"18"` with quotes is text. Remove the quotes.

Using a variable without giving it a value:

```
Main.java:4: error: variable total might not have been initialized
```

Give it a starting value, for example `int total = 0;`.

Dividing a whole number by zero is not a compile error but a runtime error: `java.lang.ArithmeticException: / by zero`.

## New words

- **Variable**: a named box that holds a value.
- **Type**: the kind of value that fits in the variable (`int`, `double`, `char`, `boolean`, `String`).
- **Declare**: create a variable by writing its type and its name.
- **Concatenate**: join texts with `+`.
- **Integer division**: dividing two `int` values; the decimals are cut off.
- **Remainder (`%`)**: what is left over from an integer division.
- **Cast**: changing a value's type, such as `(double) total`.
