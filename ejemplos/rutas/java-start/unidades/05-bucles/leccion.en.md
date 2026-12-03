<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Loops

Imagine you have to print the numbers from 1 to 100. Writing a hundred `println` calls makes no sense. A **loop** repeats a block of code as many times as needed.

## while: repeat while something holds

`while` works like an `if` that repeats: as long as the condition is `true`, it runs the block and asks again.

```java run
public class Main {
    public static void main(String[] args) {
        int count = 1;
        while (count <= 3) {
            System.out.println(count);
            count++;
        }
        System.out.println("end");
    }
}
```

Predict before you run: which numbers come out? What is `count` when the loop ends?

Each repetition is called an **iteration**. Something inside the loop has to change the condition; here it is `count++`. If nothing changes it, the loop never ends: it is an **infinite loop**.

## for: counting from one number to another

When you know how many iterations you want, `for` is handier. It puts the three parts of the counter on one line: the starting value, the condition and the step.

```java run
public class Main {
    public static void main(String[] args) {
        for (int i = 1; i <= 5; i++) {
            System.out.print(i + " ");
        }
        System.out.println();
        for (int i = 10; i > 0; i -= 3) {
            System.out.println(i);
        }
    }
}
```

Predict before you run: which numbers come out of the second loop?

Read `for (int i = 1; i <= 5; i++)` like this: "start with `i` at 1; while `i` is at most 5, run the block; after each iteration, add 1 to `i`".

## Accumulating and counting

An **accumulator** is a variable that adds something up on every iteration. You create it **before** the loop, set to 0. A **counter** is similar, but it adds 1 each time something happens.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int n = in.nextInt();
        int total = 0;
        int negatives = 0;
        for (int i = 0; i < n; i++) {
            int value = in.nextInt();
            total += value;
            if (value < 0) {
                negatives++;
            }
        }
        System.out.println(total);
        System.out.println(negatives);
    }
}
```

This example needs input: type `4` on the first line and then `5`, `-2`, `10`, `-1`, one per line.

Predict before you run: which two numbers come out? And if the first line is `0`?

Notice the pattern: first you read how many values there are, then a `for` reads exactly that many.

## break: leaving early

`break` ends the loop right there, even if the condition is still true.

```java run
public class Main {
    public static void main(String[] args) {
        for (int i = 1; i <= 100; i++) {
            if (i * i > 30) {
                System.out.println(i);
                break;
            }
        }
    }
}
```

Predict before you run: what is the first number whose square is over 30?

## do while: at least one iteration

`do { ... } while (condition);` runs the block first and asks afterwards. That is why it always does at least one iteration. It is useful, for example, to count the digits of a number, because 0 also has one digit.

```java run
public class Main {
    public static void main(String[] args) {
        int number = 0;
        int digits = 0;
        do {
            digits++;
            number = number / 10;
        } while (number > 0);
        System.out.println(digits);
    }
}
```

Predict before you run: what comes out with `0`? And if you change `number` to `4096`? What would happen with a plain `while` and 0?

## Common errors

The `for` variable only exists inside the loop:

```
Main.java:6: error: cannot find symbol
        System.out.println(i);
                           ^
  symbol:   variable i
  location: class Main
```

If you need the value afterwards, create the variable before the loop.

Counting one iteration too many or too few: `i < 5` and `i <= 5` are not the same. Before you run, check the first and the last iteration by hand.

Creating the accumulator inside the loop: `int total = 0;` inside the block goes back to 0 on every iteration. Create it outside.

Infinite loop: there is no error message, but the program never ends and Dojo stops it for taking too long. Check that something inside the loop moves the condition toward `false`.

## New words

- **Loop**: a block that repeats.
- **Iteration**: each repetition of the loop.
- **while**: repeats as long as the condition is true.
- **for**: a loop with start, condition and step on one line.
- **do while**: like `while`, but does at least one iteration.
- **Accumulator**: a variable that adds up values.
- **Counter**: a variable that adds 1 each time something happens.
- **break**: leaves the loop right away.
- **Infinite loop**: a loop whose condition never becomes false.
