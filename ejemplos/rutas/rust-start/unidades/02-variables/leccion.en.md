<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Variables, mutability, and types

A name tells you what a value stands for, from an admission count to a rainfall measurement. Rust checks types and asks you to mark the bindings whose values you intend to update.

## Choose types for your data

Use `let` to bind a name to a value. Write the type after a colon or let Rust infer it from the rest of the program. `i32` and `i64` are signed integers with 32 and 64 bits respectively. The second can hold values of larger magnitude. Use `f64` for measurements that can have a fractional part and write them with a decimal point. A `bool` holds `true` or `false`. A `char` holds one Unicode scalar, such as a letter, and uses single quotes. The strings from the previous unit use double quotes.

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

Predict before running. Will the underscores in the visit count appear in the output?

## Update or declare again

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

Predict before running. How many pairs are there and how many tickets are left over? What will the shadowed name print?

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

Predict before running. What prints for 8? Do you get the same number if you put spaces on both sides of 8?

## Common mistakes

- Reassigning an immutable binding gives E0384, `cannot assign twice to immutable variable`. Add `mut` if its value will change.
- Assigning a decimal literal to an `i32` binding gives E0308, `mismatched types`. Check the annotated type and the literal.
- If you forget `clear()`, the next read appends to the old text. The combined text no longer represents the second line's number.

## Try it

- Read a whole number of eggs and show how many boxes of six you can fill and how many eggs remain.
- Read a decimal measurement, update a mutable total, and display the total after adding the measurement twice.
