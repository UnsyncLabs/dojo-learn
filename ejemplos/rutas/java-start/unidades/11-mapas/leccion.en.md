<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Maps

In an array you look things up by position: "give me the value at index 2". Often you want to look up by name: "give me Ana's grade". A **map** stores pairs of a **key** and a **value**. The key is what you use to search, like in a contact list: the name is the key and the phone number is the value.

## HashMap: put and get

```java run
import java.util.HashMap;

public class Main {
    public static void main(String[] args) {
        HashMap<String, Integer> ages = new HashMap<>();
        ages.put("Ana", 20);
        ages.put("Leo", 31);
        System.out.println(ages.get("Leo"));
        ages.put("Ana", 21);
        System.out.println(ages.get("Ana"));
        System.out.println(ages.size());
    }
}
```

Predict before you run: which age comes out for Ana?

- `HashMap<String, Integer>` gives the type of the key and of the value. As with `ArrayList`, you write `Integer`, not `int`.
- `put(key, value)` stores the pair. If the key already existed, it **replaces** the old value. A key never repeats.
- `get(key)` returns that key's value.
- `size()` says how many keys there are.

## Is it there or not?

If you `get` a key that doesn't exist, you receive `null`, which means "nothing". There are two ways to avoid surprises.

```java run
import java.util.HashMap;

public class Main {
    public static void main(String[] args) {
        HashMap<String, String> phones = new HashMap<>();
        phones.put("Ana", "555-1234");
        System.out.println(phones.containsKey("Ana"));
        System.out.println(phones.containsKey("Bob"));
        System.out.println(phones.getOrDefault("Bob", "unknown"));
    }
}
```

Predict before you run: what does the last line print?

- `containsKey(key)` returns `true` or `false`. Use it in an `if` before `get`.
- `getOrDefault(key, other)` returns the value if the key exists and, if not, returns `other`.

## Counting with a map

The most typical use: count how many times each thing appears. For each word, read what it had (or 0 if it is new) and store one more.

```java run
import java.util.HashMap;

public class Main {
    public static void main(String[] args) {
        String[] words = {"red", "blue", "red", "green", "red"};
        HashMap<String, Integer> counts = new HashMap<>();
        for (String w : words) {
            counts.put(w, counts.getOrDefault(w, 0) + 1);
        }
        System.out.println(counts.get("red"));
        System.out.println(counts.get("blue"));
    }
}
```

Predict before you run: how many `red`s does it count?

## Walking through a map and TreeMap

With `keySet()` you get all the keys, and with a for-each you walk through them. But a `HashMap` **keeps no order**: the keys come out in whatever order suits Java, which is neither the input order nor alphabetical. If you need sorted output, use a **TreeMap**: it works the same, but keeps the keys sorted (alphabetically for texts, from smallest to largest for numbers).

```java run
import java.util.TreeMap;

public class Main {
    public static void main(String[] args) {
        String[] words = {"pear", "apple", "pear", "fig"};
        TreeMap<String, Integer> counts = new TreeMap<>();
        for (String w : words) {
            counts.put(w, counts.getOrDefault(w, 0) + 1);
        }
        for (String key : counts.keySet()) {
            System.out.println(key + " " + counts.get(key));
        }
    }
}
```

Predict before you run: which word comes out first?

In the challenges, when the output has to be sorted, use `TreeMap`. That way the result is always the same. Careful: Java's alphabetical order puts uppercase before lowercase (`Zoe` comes before `ana`).

## Common errors

Using the value of a key that doesn't exist:

```
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "java.lang.Integer.intValue()" because the return value of "java.util.HashMap.get(Object)" is null
	at Main.main(Main.java:7)
```

Read it from the end: `get` returned `null` because the key wasn't there, and `null` can't be stored in an `int`. Check first with `containsKey` or use `getOrDefault`.

Forgetting the `import`:

```
Main.java:3: error: cannot find symbol
        HashMap<String, Integer> ages = new HashMap<>();
        ^
  symbol:   class HashMap
  location: class Main
```

Add `import java.util.HashMap;` (or `java.util.TreeMap`) at the top of the file.

Storing a value of the wrong type:

```
Main.java:6: error: incompatible types: String cannot be converted to Integer
        ages.put("Ana", "20");
                        ^
```

The map expects an `Integer` and you gave it the text `"20"`. Remove the quotes or convert with `Integer.parseInt`.

## New words

- **Map**: a collection of key and value pairs.
- **Key**: what you use to search; it never repeats.
- **Value**: the data stored with each key.
- **put / get**: store and read by key.
- **containsKey**: says whether a key exists.
- **getOrDefault**: reads the value or, if it doesn't exist, a default one.
- **null**: "nothing"; `get` returns it when the key isn't there.
- **TreeMap**: a map that keeps its keys sorted.
