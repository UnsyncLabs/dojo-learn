<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Option, Result, and input

Units 2 and 3 used a recipe to read numbers. Now you can distinguish missing input, a successful read, and text that cannot become a number, and decide how your program responds.

## Represent a missing value

**Option**. A type for a present or absent value. `Some(7)` holds 7 and `None` means no value.

`Option<T>` is an enum with `Some(T)` for a present value and `None` for absence. The concrete value type takes the place of `T`. For example, an array's `get` returns a reference in `Some` when the index exists. Use `match` to open the variant or `unwrap_or` to choose a fallback. The present value in this example is a reference to an integer, so the fallback is also a reference.

```rust run
fn main() {
    let temperatures = [8, 10];
    println!("{}", temperatures.get(0).unwrap_or(&-1));
    println!("{}", temperatures.get(2).unwrap_or(&-1));
}
```

Predict before you run: Which call yields the fallback? What if a present value equals the fallback?

Check the example output.

```text
8
-1
```

## Separate reading from parsing

**Result**. A type that distinguishes success from error. `Ok(7)` holds 7 and `Err(error)` holds the failure.

**Buffer**. A place to hold text as it arrives. An empty `String` works as a buffer for `read_line`.

`read_line(&mut line)` appends text to the buffer, including the newline if one was read. It returns `std::io::Result<usize>`. `Ok(n)` gives the number of bytes appended and `Ok(0)` means end of input. An empty line ending in a newline adds at least one byte. `Err(error)` signals a read failure. A successful read can still bring letters where you expect a number. After `trim()`, `parse::<i32>()` returns another `Result` because the format or size can be invalid. `unwrap()` panics on an error. `unwrap_or` continues with a fallback. Enter ` 17 ` at the workbench, then try `x`.

```rust run
fn main() {
    let mut line = String::new();
    match std::io::stdin().read_line(&mut line) {
        Ok(0) => println!("EOF"),
        Ok(_) => println!("{}", line.trim().parse::<i32>().unwrap_or(-1)),
        Err(_) => println!("ERR"),
    }
}
```

Predict before you run: What prints with spaces around 17? What prints with x?

Check the example output.

```text
17
```

## Return an error with ?

**Propagate**. To pass an error back to code that called a function. The `?` operator can do it automatically.

Inside a function returning a compatible `Result`, `?` takes the value out of `Ok` and continues the calculation. On `Err` it returns the error to the caller immediately. Declare `Result<i32, ParseIntError>` to distinguish the success value from a parse error. Wrap the successful result in `Ok(...)`. The caller can use `match` to decide what to do, leaving that decision outside the function that parses.

```rust run
use std::num::ParseIntError;

fn compare(text: &str) -> Result<bool, ParseIntError> {
    let number: i32 = text.trim().parse()?;
    Ok(number > 5)
}

fn main() {
    for text in [" 7 ", "?", "4"] {
        match compare(text) {
            Ok(above) => println!("{}", above),
            Err(_) => println!("ERR"),
        }
    }
}
```

Predict before you run: Which calls reach the comparison? Which returns an error early?

Check the example output.

```text
true
ERR
false
```

## Read until end of input

`stdin().lines()` yields a result for each line. It strips line endings and keeps the remaining whitespace. Use `for` to consume the whole iterator. To separate a header, call `next()` on a mutable iterator. It gives `Some(Ok(text))` for a successful line, `Some(Err(error))` for a read failure, and `None` at the end. A `while let Some(line) = lines.next()` lets you read more than one value in a single iteration. For this example, enter `8` and `oops` on separate lines.

```rust run
fn main() {
    for line in std::io::stdin().lines() {
        match line {
            Ok(text) => match text.trim().parse::<i32>() {
                Ok(number) => println!("{}", number),
                Err(_) => println!("ERR"),
            },
            Err(_) => break,
        }
    }
}
```

Predict before you run: What prints for each line? What will you see if you add a blank line between them?

Check the example output.

```text
8
ERR
```

## Common errors

With `"7".parse()?` in a `main` that returns `()`, Rust has no way to return the error. Use `?` inside a function that returns a `Result`, then handle that result in `main`. The message looks like this.

```text
error[E0277]: the `?` operator can only be used in a function that returns `Result` or `Option` (or another type that implements `FromResidual`)
```

- A leftover newline can cause a parse error. Use `trim()` if outer whitespace is separate from the value.
- When reusing a `String` with repeated `read_line` calls, use `clear()` if you want to keep only the latest line.

## Try it

- Read an integer and use 20 as the fallback if conversion fails.
- Use `lines()` to count successful and failed conversions.

## New words

- **Option**. A type for a present or absent value.
- **Result**. A type that distinguishes success from error.
- **Buffer**. A place to hold text as it arrives.
- **Propagate**. To pass an error back to code that called a function.
