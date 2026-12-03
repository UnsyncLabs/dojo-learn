<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Vectors and iterators

**Vector**. An ordered collection that can grow. `vec![3, 4]` starts with two integers.

An array has a fixed length. When the amount of data depends on what comes in, a vector lets you start with what you have and grow it as you read.

## Build a collection that grows

A `Vec<i32>` stores integers of one type in the order they were added. Start empty with `Vec::new()` or list initial values with `vec![...]`. Declare the vector with `mut` to call `push`, which appends an item. Indices start at zero as they do with arrays. Borrow a slice when you want to share just one stretch of the collection.

```rust run
fn main() {
    let mut weights = vec![4, 9];
    weights.push(2);
    let tail = &weights[1..];
    println!("{} {}", weights.len(), tail[0]);
}
```

Predict before you run: What gets appended? Which element is first in the slice?

Check the example output.

```text
3 9
```

## Transform and sum

**Iterator**. A value that yields items one at a time. `scores.iter()` borrows one item per step.

**Closure**. A short function written without a name. `|price| price * 2` receives a price and doubles it.

`iter()` visits references to items while leaving the vector available. For `Copy` data such as integers, add `copied()` to iterate over values. An expression such as `|price| price * 2` is a closure. Its parameters go between the bars. `map` applies the closure to each item and yields another iterator. `sum` pulls all those results and adds them. Annotate the total to tell Rust the type it should return.

```rust run
fn main() {
    let prices = vec![3, 5, 2];
    let total: i32 = prices.iter().copied().map(|price| price * 2).sum();
    println!("{} {}", total, prices[0]);
}
```

Predict before you run: What does the iterator sum to? Did the first stored price change?

Check the example output.

```text
20 3
```

## Filter while keeping positions

`enumerate()` produces an index-value pair, starting at zero. Put it before `filter` to keep the original positions. `filter` lends each pair to the closure to ask whether to keep it. The pattern `|&(_, score)|` opens the reference, ignores the index in the condition, and copies the integer. The loop still receives the whole pair. To get just the number that passed, call `count()` on the filtered iterator.

```rust run
fn main() {
    let scores = vec![2, 7, 5];
    for (index, score) in scores.iter().copied().enumerate().filter(|&(_, score)| score >= 5) {
        println!("{} {}", index, score);
    }
}
```

Predict before you run: Does the position of 5 print? Which indices would you expect if you filtered before numbering?

Check the example output.

```text
1 7
2 5
```

## Common errors

`for score in scores` consumes the vector. Afterward, `scores.len()` tries to borrow it after it moved. If you need the vector after the loop, iterate with `scores.iter()`. The message looks like this.

```text
error[E0382]: borrow of moved value: `scores`
```

- An index equal to the length is out of bounds. If the index comes from input, check the limit before using it.
- A filter using `>` drops values equal to the minimum. Test the boundary value itself.

## Try it

- Append three distances to a vector and sum only the odd values.
- Number a vector of scores and show the positions where the value is zero.

## New words

- **Vector**. An ordered collection that can grow.
- **Iterator**. A value that yields items one at a time.
- **Closure**. A short function written without a name.
