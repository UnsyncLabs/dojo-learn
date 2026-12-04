<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Decisions

So far your program ran every line, one after another. Now it is going to choose: if something happens, it does one thing; if not, it does another.

## Comparing values

A **comparison** asks something about two values and answers `true` or `false`. The result is a `boolean`.

- `==` equal, `!=` not equal
- `<` less than, `>` greater than
- `<=` less than or equal, `>=` greater than or equal

```java run
public class Main {
    public static void main(String[] args) {
        int age = 17;
        System.out.println(age >= 18);
        System.out.println(age == 17);
        System.out.println(age != 17);
    }
}
```

Predict before you run: which three values come out?

Careful: `=` stores a value and `==` compares. They are different things.

## if: doing something only sometimes

`if` runs a block only when the condition in parentheses is `true`. The block goes between braces.

```java run
public class Main {
    public static void main(String[] args) {
        int temperature = 31;
        if (temperature > 30) {
            System.out.println("hot");
        }
        System.out.println("done");
    }
}
```

Predict before you run: what comes out if you change `31` to `30`?

The `done` line is outside the braces, so it always runs.

## else: the other path

`else` goes right after the `if` block and runs when the condition is `false`. One of the two blocks always runs, never both.

```java run
public class Main {
    public static void main(String[] args) {
        int number = 7;
        if (number % 2 == 0) {
            System.out.println("even");
        } else {
            System.out.println("odd");
        }
    }
}
```

Predict before you run: what comes out with `7`? And with `0`?

`number % 2` is the remainder after dividing by 2. If it is 0, the number is even. Careful with negatives: in Java `-3 % 2` is `-1`, not `1`. That is why asking `== 0` is safer than asking `== 1`.

## else if: several options

With `else if` you chain questions. Java checks them **from top to bottom** and enters the **first** one that is true. The rest are skipped.

```java run
public class Main {
    public static void main(String[] args) {
        int score = 85;
        if (score >= 90) {
            System.out.println("A");
        } else if (score >= 80) {
            System.out.println("B");
        } else if (score >= 70) {
            System.out.println("C");
        } else {
            System.out.println("F");
        }
    }
}
```

Predict before you run: which letter comes out with `85`? And if you put the `score >= 70` question first?

Order matters: if you ask `score >= 70` first, a 95 goes in there and never reaches the `A`.

## Combining conditions: &&, || and !

- `a && b` (and): true if **both** are true.
- `a || b` (or): true if **at least one** is true.
- `!a` (not): flips the value.

```java run
public class Main {
    public static void main(String[] args) {
        int hour = 22;
        boolean weekend = false;
        if (hour >= 9 && hour < 18) {
            System.out.println("open");
        } else {
            System.out.println("closed");
        }
        if (weekend || hour >= 20) {
            System.out.println("relax");
        }
        System.out.println(!weekend);
    }
}
```

Predict before you run: which three lines come out?

To check whether a number is in a range, like between 9 and 18, you need two comparisons joined with `&&`. In Java you cannot write `9 <= hour < 18`.

To compare texts (`String`) don't use `==`; use `name.equals("Ana")`. You will study it in unit 8.

## Common errors

Using `=` instead of `==`:

```
Main.java:4: error: incompatible types: int cannot be converted to boolean
        if (x = 5) {
              ^
```

`x = 5` stores a 5, it does not compare. The `if` needs a `boolean`. Write `x == 5`.

Putting `;` after the `if`:

```
Main.java:8: error: 'else' without 'if'
        else {
        ^
```

With `if (x > 3);` the semicolon closes the `if` right there, empty. The next block is left on its own and the `else` no longer has an `if`. Remove that `;`. If there is no `else`, you get no error at all, but the block always runs: a silent bug.

Forgetting the braces: without `{ }`, the `if` only controls the first line after it. Always use braces, even for a single line.

## New words

- **Condition**: an expression that is `true` or `false`, such as `age >= 18`.
- **Comparison**: the operators `==`, `!=`, `<`, `>`, `<=`, `>=`.
- **if / else**: run one block or the other depending on the condition.
- **else if**: adds another question when the previous ones were false.
- **Block**: the lines between `{` and `}`.
- **&& / || / !**: "and", "or" and "not" for combining conditions.
