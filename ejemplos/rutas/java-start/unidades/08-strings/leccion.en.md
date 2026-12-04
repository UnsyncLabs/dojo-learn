<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Working with String

A `String` is a text. Inside, it works almost like an array of `char`: each letter has an index that starts at 0. The difference is that you handle it with **methods**, called with a dot: `text.method()`.

## length and charAt: measuring and reading a letter

```java run
public class Main {
    public static void main(String[] args) {
        String word = "Java";
        System.out.println(word.length());
        System.out.println(word.charAt(0));
        System.out.println(word.charAt(word.length() - 1));
    }
}
```

Predict before you run: which three lines come out?

- `length()` says how many characters it has. On a `String` it has parentheses.
- `charAt(i)` returns the character at index `i`, as a `char`.
- The last character is at `length() - 1`, just like in arrays.

## Walking through a text letter by letter

With a `for` and `charAt` you visit each character. That way you can count or search.

```java run
public class Main {
    public static void main(String[] args) {
        String text = "banana";
        int count = 0;
        for (int i = 0; i < text.length(); i++) {
            if (text.charAt(i) == 'a') {
                count++;
            }
        }
        System.out.println(count);
    }
}
```

Predict before you run: how many `a`s does it count?

Look at the quotes: `'a'` with single quotes is a `char`, a single letter. `"a"` with double quotes is a `String`. A `char` can be compared with `==`.

## substring: cutting

`substring(from, to)` returns a new piece. It includes index `from` and does **not** include `to`. With a single number, it cuts from there to the end.

```java run
public class Main {
    public static void main(String[] args) {
        String date = "2026-12-03";
        System.out.println(date.substring(0, 4));
        System.out.println(date.substring(5, 7));
        System.out.println(date.substring(8));
    }
}
```

Predict before you run: what does each line print?

A trick to avoid mistakes: `to - from` is the number of characters you get. `substring(0, 4)` gives 4 characters.

## indexOf: searching

`indexOf(x)` says at which index `x` first appears. If it doesn't appear, it returns `-1`. It works with a `char` or a `String`.

```java run
public class Main {
    public static void main(String[] args) {
        String email = "ana@mail.com";
        int at = email.indexOf('@');
        System.out.println(at);
        System.out.println(email.substring(0, at));
        System.out.println(email.indexOf("xyz"));
    }
}
```

Predict before you run: which number comes out on the first line?

`indexOf` and `substring` together let you split a text into pieces. Always check for `-1` before cutting.

## equals versus ==

To know whether two texts are equal, use `equals`. Do **not** use `==` with `String`.

```java run
public class Main {
    public static void main(String[] args) {
        String a = "hello";
        String b = "hel";
        b = b + "lo";
        System.out.println(a == b);
        System.out.println(a.equals(b));
        System.out.println("YES".equalsIgnoreCase("yes"));
    }
}
```

Predict before you run: do you get two `true`s?

`==` asks whether the two variables point to **the same object** in memory (an object is a value stored in memory; you will see it in unit 9), not whether they have the same letters. `b` was built while the program was running, so it is another object even though it says the same, and `==` gives `false`. Sometimes `==` seems to work by chance, which is why this mistake is so tricky. `equals` compares letter by letter. `equalsIgnoreCase` does the same without telling uppercase from lowercase.

Other useful methods: `toUpperCase()` and `toLowerCase()` return the text in uppercase or lowercase, and `trim()` removes spaces at the start and the end. None of them changes the original text: they all return a new one. That's why you write `s = s.trim();`.

## Common errors

Reading past the end:

```
Exception in thread "main" java.lang.StringIndexOutOfBoundsException: Index 3 out of bounds for length 3
	at Main.main(Main.java:4)
```

The text has 3 characters (indexes 0, 1 and 2) and you asked for 3. With `substring` the message says `Range [1, 5) out of bounds for length 3`: the cut goes past the text.

Comparing a `char` with a `String`:

```
Main.java:4: error: bad operand types for binary operator '=='
        if (word.charAt(0) == "c") {
                           ^
  first type:  char
  second type: String
```

`charAt` returns a `char`. Use single quotes: `'c'`.

Forgetting the parentheses of `length()`:

```
Main.java:4: error: cannot find symbol
        System.out.println(word.length);
                               ^
  symbol:   variable length
  location: variable word of type String
```

On a `String`, `length` is a method and needs `()`.

## New words

- **charAt(i)**: returns the character at index `i`.
- **substring(a, b)**: the piece from `a` up to just before `b`.
- **indexOf(x)**: the first index where `x` is, or `-1` if it isn't there.
- **equals**: compares two texts letter by letter.
- **equalsIgnoreCase**: like `equals`, ignoring uppercase.
- **==**: with texts, checks whether they are the same object; don't use it to compare `String`s.
- **trim**: removes spaces at the start and the end.
