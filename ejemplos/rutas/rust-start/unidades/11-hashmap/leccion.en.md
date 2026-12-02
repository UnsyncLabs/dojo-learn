<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# HashMap and counting

If market stalls report numbers in any order, you can keep a total for each stall. A HashMap associates a key with its value and lets you update a total without searching through every pair yourself.

## Look up a key

Import `std::collections::HashMap`. Each key in a map is unique and gives access to a value. All keys share a type, and all values share a type, which may also be the key type. `insert` adds a pair or replaces the value if the key is already there. `get` borrows the value through an `Option`. `len()` counts distinct keys even if one of them has been updated many times.

```rust run
use std::collections::HashMap;

fn main() {
    let mut stock = HashMap::new();
    stock.insert(7, 3);
    stock.insert(7, 5);
    println!("{}", stock.get(&7).unwrap_or(&0));
    println!("{}", stock.get(&9).unwrap_or(&0));
    println!("{}", stock.len());
}
```

Predict before running. How many keys are there? Which value does key 7 keep?

## Accumulate with entry

To count, look up the entry with `entry(key)`. Chaining `or_insert(0)` gives you a mutable reference to the existing value or the newly inserted zero. The star in `*total` accesses the integer behind the reference so you can update it in the map. Repeat that operation in a loop, whether it is the first visit or a later one. Change zero only if the problem requires a different initial value.

```rust run
use std::collections::HashMap;

fn main() {
    let mut counts = HashMap::new();
    for code in [3, 2, 3, 3] {
        let total = counts.entry(code).or_insert(0);
        *total += 1;
    }
    println!("{}", counts.get(&3).unwrap_or(&0));
}
```

Predict before running. When is zero inserted for key 3? Which value ends up in the map?

## Iterate over pairs and sort

Iterating a HashMap gives you pairs in an unspecified order. If you still need the map, `iter()` borrows its keys and values. When you're done accumulating, `into_iter()` consumes the map and gives you owned pairs. Use `collect()` to gather them into a `Vec<_>`; the underscore lets Rust infer the type of each pair. `sort()` compares pairs by first field and uses the second to break a tie. Since the keys are unique, put the key first. The resulting report has the same order every time.

```rust run
use std::collections::HashMap;

fn main() {
    let mut counts = HashMap::new();
    for code in [10, 2, 10] {
        *counts.entry(code).or_insert(0) += 1;
    }
    let mut rows: Vec<_> = counts.into_iter().collect();
    rows.sort();
    for (code, count) in rows {
        println!("{} {}", code, count);
    }
}
```

Predict before running. Does 2 or 10 come first? How would that change if you treated the keys as text?

## Common mistakes

- Calling `insert(key, 1)` each time replaces the old count. Find the existing entry and increment it.
- Sorting numbers after converting them to text puts `10` before `2`. Sort keys with the type required by the output.
- Printing while iterating the map may look right one time by chance. Sort the pairs before printing.

## Try it

- Count occurrences of three codes in a template and check the result for a missing code.
- Accumulate positive and negative adjustments by crate number and sort rows by crate.
