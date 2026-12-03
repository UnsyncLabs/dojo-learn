<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Borrows and slices

**Borrow**. Temporary use of a value that still belongs to another name. `&label` lets you read the label.

A borrow lets a function work with data owned by another binding. It can measure a label, adjust it in place, or examine a stretch of readings without copying the whole collection.

## Read through a shared reference

Write `&label` to create a shared reference to a value. You can pass it to a parameter that accepts a reference, such as `&String`. The owner keeps the value. You can have several shared references to the same data at once and use them to read it. For read-only text, `&str` is often a good choice because it accepts a literal or a view of a `String`. When a call expects `&str`, you can pass `&label` and Rust adapts the reference.

```rust run
fn size(text: &str) -> usize {
    text.len()
}

fn main() {
    let label = String::from("MAP");
    println!("{}", size(&label));
    println!("{}", size("A"));
    println!("{}", label);
}
```

Predict before you run: What lengths print? Can you still use label after calling size?

Check the example output.

```text
3
1
MAP
```

## Modify through an exclusive borrow

**Mutable reference**. Temporary permission to change a value. With `&mut label`, you can append text to the label.

To let a function modify a `String`, declare an `&mut String` parameter and pass it `&mut label`. The owner's binding must also be mutable. While the mutable borrow is in use, there can be no other borrow of the same value, shared or mutable. A reference can stop being in use after its last read, even while its name is still in scope. After a short call that returns no reference, you can use the owner again.

```rust run
fn stamp(label: &mut String) {
    label.push_str("!");
}

fn main() {
    let mut label = String::from("A");
    let preview = &label;
    println!("{}", preview);
    stamp(&mut label);
    println!("{}", label);
}
```

Predict before you run: Which version prints first? Which borrow would still be active if you moved the preview print to the end?

Check the example output.

```text
A
A!
```

## Take a slice of text or an array

**Slice**. A borrowed view of a continuous stretch. `&readings[1..3]` shows items at indices 1 and 2.

**UTF-8**. A way to store text in bytes. `A` takes one byte and `é` takes two.

A slice is a borrowed view of a contiguous stretch of data. An array like `[4, 9, 2]` stores three values of the same type. Its indices start at zero. The range in `&readings[1..3]` includes 1 and excludes 3. The resulting `&[i32]` slice also starts at index zero, and you can pass it to a function without copying its elements. `usize` is the integer type for lengths and indices. A text slice has type `&str`, and its range counts bytes. In ASCII, each character takes one byte. For UTF-8 text in general, both endpoints must fall on character boundaries.

```rust run
fn main() {
    let readings = [4, 9, 2];
    let window: &[i32] = &readings[1..3];
    let code = "AB12";
    let prefix = &code[0..2];
    println!("{} {}", window[0], window.len());
    println!("{}", prefix);
}
```

Predict before you run: What is at index zero of the slice? How many letters of the code print?

Check the example output.

```text
9 2
AB
```

## Common errors

If `preview` still needs to read through `&label`, Rust rejects a mutable borrow at the same time. Display `preview` before taking `&mut label`, then edit the label. The message looks like this.

```text
error[E0502]: cannot borrow `label` as mutable because it is also borrowed as immutable
```

- Two active mutable borrows cause E0499, “cannot borrow `label` as mutable more than once at a time”. Finish using the first before taking another.
- A range outside an array can fail at runtime. With text, an endpoint that cuts through a UTF-8 character can also fail.

## Try it

- Slice off the last two bytes of an ASCII code and pass them to a function that reports their length.
- Take two different windows of a five-reading array and use the same function to sum both.

## New words

- **Borrow**. Temporary use of a value that still belongs to another name.
- **Mutable reference**. Temporary permission to change a value.
- **Slice**. A borrowed view of a continuous stretch.
- **UTF-8**. A way to store text in bytes.
