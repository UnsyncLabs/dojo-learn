<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Variables, mutability, and types

**Type**. A rule for the values a piece of data can hold. `i32` accepts integers such as `-3`.

**Binding**. An association between a name and a value. `let score = 3;` binds `score` to 3.

A name tells you what a value stands for, from an admission count to a rainfall measurement. Rust checks types and asks you to mark the bindings whose values you intend to update.

## Choose types for your data

**Bit**. A binary digit with a value of 0 or 1. An integer with more bits can hold a larger range of values.

Use `let` to bind a name to a value. Write the type after a colon or let Rust infer it from the rest of the program. `i32` and `i64` are signed integers with 32 and 64 bits respectively. The second can hold values of larger magnitude. Use `f64` for measurements that can have a fractional part and write them with a decimal point. A `bool` holds `true` or `false`. A `char` holds one Unicode value, such as the letter A, and uses single quotes. The strings from the previous unit use double quotes.

```rust run
fn main() {
    let level: i32 = -2;
    let visits: i64 = 3_000_000_000;
    let length: f64 = 2.5;
    let open: bool = true;
    let row: char = 'A';
    println!("{} {} {} {} {}", level, visits, length, open, row);
}
```

Predict before you run: Will the underscores in the visit count appear in the output?

Check the example output.

```text
-2 3000000000 2.5 true A
```

## Update or declare again

**Mutable**. Able to change. With `let mut score = 3;`, you can assign a different integer to `score`.

A `let` binding is immutable by default. With `let mut` you can assign a new value of the same type. The `=` operator stores the result of the expression on the right. For integers, `/` drops the fractional part toward zero and `%` gives the remainder. If you use `let` again with the same name, you create a new binding that hides the old one. This is called shadowing. The right side can still use the old value. The new binding can even have a different type.

```rust run
fn main() {
    let mut tickets = 11;
    tickets = tickets + 2;
    let pairs = tickets / 2;
    println!("{} {}", pairs, tickets % 2);
    let pairs = "OK";
    println!("{}", pairs);
}
```

Predict before you run: How many pairs are there and how many tickets are left over? What will the shadowed name print?

Check the example output.

```text
6 1
OK
```

## Use the input recipe

For this unit's challenges, follow this recipe and change only the number's name and type as needed. `String::new()` prepares an empty text buffer, and `read_line` appends the next line to it. `&mut line` lets the read change the buffer. `trim()` removes the trailing newline and surrounding whitespace. `parse()` converts the text to the annotated type, and `unwrap()` stops the program if the operation fails. In unit 10 you'll see what those calls mean in detail and how to handle failures. To read another line, call `line.clear()` before repeating the recipe. Enter `8` in the workbench input box.

```rust run
fn main() {
    let mut line = String::new();
    std::io::stdin().read_line(&mut line).unwrap();
    let count: i32 = line.trim().parse().unwrap();
    println!("{}", count + 1);
}
```

Predict before you run: What prints for 8? Do you get the same number if you put spaces on both sides of 8?

Check the example output.

```text
9
```

## Common errors

After `let score = 3;`, assigning `score = 4;` fails because the binding is immutable. Use `let mut score = 3;` if you need to update it. The message looks like this.

```text
error[E0384]: cannot assign twice to immutable variable `score`
```

- Assigning a decimal literal to an `i32` binding gives E0308, `mismatched types`. Check the annotated type and the literal.
- If you forget `clear()`, the next read appends to the old text. The combined text no longer represents the second line's number.

## Try it

- Read a whole number of eggs and show how many boxes of six you can fill and how many eggs remain.
- Read a decimal measurement, update a mutable total, and display the total after adding the measurement twice.

## New words

- **Type**. A rule for the values a piece of data can hold.
- **Binding**. An association between a name and a value.
- **Bit**. A binary digit with a value of 0 or 1.
- **Mutable**. Able to change.
