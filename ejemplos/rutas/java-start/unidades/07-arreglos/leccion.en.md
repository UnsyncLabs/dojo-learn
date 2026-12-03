<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Arrays and lists

Until now each variable held a single value. If you have the grades of 30 students, you don't want 30 variables. An **array** holds many values of the same type under one name, one after another.

## Your first array

Write the type followed by `[]`. The values go between braces, separated by commas.

```java run
public class Main {
    public static void main(String[] args) {
        int[] grades = {70, 85, 92};
        System.out.println(grades[0]);
        System.out.println(grades[2]);
        System.out.println(grades.length);
    }
}
```

Predict before you run: which three numbers come out?

- Each value sits in a numbered position called an **index**. The first index is `0`, not `1`.
- `grades[2]` reads the value at index 2, which is the third one.
- `grades.length` is the **size**: how many values fit. It has no parentheses.
- The last index is always `length - 1`.

## Create an empty array and fill it

If you don't know the values when you write the program, create the array with `new` and its size. Java fills it with zeros. Then you change each slot with `=`.

```java run
public class Main {
    public static void main(String[] args) {
        int[] squares = new int[4];
        for (int i = 0; i < squares.length; i++) {
            squares[i] = i * i;
        }
        for (int i = 0; i < squares.length; i++) {
            System.out.println(i + " -> " + squares[i]);
        }
    }
}
```

Predict before you run: what value does `squares[3]` hold?

A `for` loop with `i` from `0` while `i < length` is the usual way to **walk through** an array: visit each slot once. With `Scanner` you can first read how many values are coming, create `new int[n]` and fill it in a loop.

## for-each: walking without an index

When you only want to read each value and don't care about the index, there is a shorter `for`, the **for-each**. Read it as "for each `g` in `grades`".

```java run
public class Main {
    public static void main(String[] args) {
        int[] grades = {70, 85, 92};
        int sum = 0;
        for (int g : grades) {
            sum = sum + g;
        }
        System.out.println(sum);
    }
}
```

Predict before you run: what is `sum` at the end?

On each round, `g` takes the next value of the array. It can't change slots: for that, use the `for` with an index.

## ArrayList: a list that grows

An array has a fixed size from the moment you create it. If you don't know how many values will arrive, use an **ArrayList**: a list that grows each time you add something. You have to import it, just like `Scanner`.

```java run
import java.util.ArrayList;

public class Main {
    public static void main(String[] args) {
        ArrayList<String> names = new ArrayList<>();
        names.add("Ana");
        names.add("Leo");
        names.add("Mia");
        System.out.println(names.size());
        System.out.println(names.get(1));
        for (String n : names) {
            System.out.println(n);
        }
    }
}
```

Predict before you run: which name comes out on the second line?

- `ArrayList<String>` says what type the list holds, between `< >`.
- `add(x)` adds to the end. `get(i)` reads index `i`. `size()` says how many there are, with parentheses.
- `set(i, x)` changes the value at index `i`, and `contains(x)` says whether `x` is in the list.

To store numbers you don't write `int` between `< >`, but `Integer`: `ArrayList<Integer>`. `Integer` is the "object" version of `int`; Java converts between the two by itself. You will understand the object part in unit 9.

## The mold, again

You can now read `String[] args` in `main`: it is an array of texts. It receives data when the program is started from a terminal. In Dojo it always arrives empty and we won't use it.

## Common errors

Reading an index that doesn't exist:

```
Exception in thread "main" java.lang.ArrayIndexOutOfBoundsException: Index 3 out of bounds for length 3
	at Main.main(Main.java:4)
```

The array has 3 values, so its indexes are 0, 1 and 2. Index 3 is outside. It usually happens with `i <= length` instead of `i < length`. With `ArrayList` the message is similar: `IndexOutOfBoundsException`.

Putting a basic type between `< >`:

```
Main.java:5: error: unexpected type
        ArrayList<int> nums = new ArrayList<>();
                  ^
  required: reference
  found:    int
```

`ArrayList` only holds objects (`reference`). Change `int` to `Integer`.

Using parentheses with `length` on an array:

```
Main.java:4: error: cannot find symbol
        System.out.println(nums.length());
                               ^
  symbol:   method length()
  location: variable nums of type int[]
```

On an array it is `length` without parentheses. On an `ArrayList` it is `size()`, and on a `String` it is `length()` with parentheses. Yes, three different spellings.

## New words

- **Array**: several values of the same type under one name, with a fixed size.
- **Index**: the position of a value; it starts at 0.
- **length**: the size of an array, without parentheses.
- **Walk through**: visit each value once with a loop.
- **for-each**: `for (type x : collection)`, walks without an index.
- **ArrayList**: a list that grows with `add`, is read with `get` and measured with `size()`.
- **Integer**: how you write `int` between `< >`.
