<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Vectors and iterators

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

Predict before running. What gets appended? Which element is first in the slice?

## Transform and sum

`iter()` visits references to items while leaving the vector available. For `Copy` data such as integers, add `copied()` to iterate over values. An expression such as `|price| price * 2` is a closure. Its parameters go between the bars. `map` applies the closure to each item and yields another iterator. `sum` pulls all those results and adds them. Annotate the total to tell Rust the type it should return.

```rust run
fn main() {
    let prices = vec![3, 5, 2];
    let total: i32 = prices.iter().copied().map(|price| price * 2).sum();
    println!("{} {}", total, prices[0]);
}
```

Predict before running. What does the iterator sum to? Did the first stored price change?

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

Predict before running. Does the position of 5 print? Which indices would you expect if you filtered before numbering?

## Common mistakes

- An index equal to the length is out of bounds. If the index comes from input, check the limit before using it.
- `for value in scores` takes the vector. Using it afterward can give E0382, `borrow of moved value`. Iterate through a borrow with `scores.iter()`.
- A filter using `>` drops values equal to the minimum. Test the boundary value itself.

## Try it

- Append three distances to a vector and sum only the odd values.
- Number a vector of scores and show the positions where the value is zero.
