<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Ownership and moves

**Ownership**. The rule for who holds each value. After moving a `String`, its new owner can use it.

When you edit a text label, you may want to keep the original as well. Ownership lets you tell which binding holds the text, who can receive it, and when you need another copy.

## Tell String and &str apart

**Literal**. A value written directly in the code. `"A"` is a text literal.

**Byte**. A group of eight bits. In ASCII, the letter A takes one byte.

A literal such as `"A"` is an `&str`, a view of text. Use it directly when you need to print a fixed label. To build text that you own and can grow, make a `String` with `String::from` or start empty with `String::new`. With a mutable binding, `push_str` appends text. You can pass a literal to that method. `len()` counts bytes, which match the number of characters for ASCII. In the next unit you'll look more closely at what makes text a view.

```rust run
fn main() {
    let code: &str = "A";
    let mut label = String::from(code);
    label.push_str("2");
    println!("{}", code);
    println!("{} {}", label, label.len());
}
```

Predict before you run: Which text changes when you append 2? What length prints?

Check the example output.

```text
A
A2 2
```

## Follow the move

**Move**. Transfer of a value's ownership to another name or function. `let copy = label;` moves a `String`.

A `String` owns its storage. Assign it to a new binding and Rust transfers ownership, so the old binding can no longer access it. Passing a `String` to a `String` parameter does the same. If the function returns the value, the caller can receive it under another name. Simple types such as `i32` implement `Copy`. When you assign an `i32` to another binding, both remain usable. Formatting a `String` with `println!` only borrows it, so you can print it again.

```rust run
fn mark(mut label: String) -> String {
    label.push_str("!");
    label
}

fn main() {
    let label = String::from("A");
    let marked = mark(label);
    println!("{}", marked);
    println!("{}", marked);
}
```

Predict before you run: Which binding holds the value returned by the function? Could you print label after calling mark?

Check the example output.

```text
A!
A!
```

## Clone when you need both versions

Call `clone()` to create a second `String` with the same bytes. Each one has its own storage. Appending a mark to the copy leaves the original's contents intact. Copying text costs time and space, so consider whether you will use both versions. With the stdin recipe, `line` already holds a `String`. To keep the trailing newline out of the stored text, `line.trim().to_string()` trims surrounding whitespace and makes an owned `String` from the result.

```rust run
fn main() {
    let original = String::from("B");
    let mut copy = original.clone();
    copy.push_str("2");
    println!("{}", original);
    println!("{}", copy);
}
```

Predict before you run: Which string includes 2? What would happen to the original binding if you replaced the clone with a direct assignment?

Check the example output.

```text
B
B2
```

## Common errors

With `let owned = label;`, the `String` moves to `owned`. If you then try to print `label`, Rust reports that the value moved. Use `owned` or clone the text first if you need both. The message looks like this.

```text
error[E0382]: borrow of moved value: `label`
```

- Passing a literal to a `String` parameter gives E0308, `mismatched types`. The literal has type `&str`.
- A copy made after editing holds the already edited text. Decide when you need to save the earlier version.

## Try it

- Write a function that takes an owned label, appends a period, and returns it for printing.
- Clone a two-letter label and build two versions with different suffixes. Display the original first.

## New words

- **Ownership**. The rule for who holds each value.
- **Literal**. A value written directly in the code.
- **Byte**. A group of eight bits.
- **Move**. Transfer of a value's ownership to another name or function.
