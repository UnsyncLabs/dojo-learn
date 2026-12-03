<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Before you code

## Give two instructions

A **program** is a list of instructions the computer follows literally, like a recipe. In this example, the first instruction displays `Hello` and the second displays `Dojo`. Change a letter and the text on screen changes.

```rust run
fn main() {
    println!("Hello");
    println!("Dojo");
}
```

Predict before you run: which of the two words will appear first?

Rust needs a **compiler**, a program that checks and translates your instructions before running them. Here the compiler is `rustc`. If something is wrong, it stops translating and points to where you should look. The line `fn main() {` marks the start of the program and `}` marks the end. These lines form the mold that unit 1 explains. Inside the mold, `println!` displays the text and the semicolon ends the instruction.

## Give your program some data

**Output** is what the program displays, like the two lines in the first example. **Input** is what your program receives, like a number you type.

For this example, type `7` in the input box before you click **Run**. The output is one line with `7`.

```rust run
fn main() {
    let mut line = String::new();
    std::io::stdin().read_line(&mut line).unwrap();
    let number: i32 = line.trim().parse().unwrap();
    println!("{number}");
}
```

Predict before you run: what would appear if you typed `-3`?

`read_line` saves what you typed in `line`. `trim()` removes whitespace at the ends, including the line break. `parse()` converts the text into an integer, a number with no fractional part. `i32` is one Rust integer type. `unwrap()` takes the result of each step or stops the program if it failed. For now, copy the mold. Units 2, 6, and 10 explain the pieces.

## Read the first error

An **error** is a problem that stops the program or prevents it from starting. Look at this version with one character missing:

```rust
fn main() {
    println!("Hello")
    println!("Dojo");
}
```

Look for the filename and line number in the message. Then read the description and see where the `^` points. Sometimes you need to fix the end of the previous line.

```text
main.rs:2:22
error: expected `;`, found `println`
```

In `main.rs:2:22`, 2 is the line number and 22 is the column, the position within the line. The word `expected` says what Rust expected: a semicolon. Add it to the end of the first instruction. Run it again to check the fix.

## Practice in Dojo

1. Read the example and predict what it will display.
2. Click **Try in the practice desk** to copy the example to the editor. Click **Run** and compare the output to your prediction.
3. Change the text or number in the editor and try again.
4. Open a challenge and follow the numbered steps in the starter code. **Comments** are notes for you, so the computer skips them. They begin with `//`.
5. If you get stuck, read a **hint**. Dojo tests your challenge code with several inputs. Match the words, capitalization, and line count the challenge asks for.

## Common errors

```text
ParseIntError { kind: InvalidDigit }
```

If you enter `seven`, the conversion fails and the message includes this text. Enter digits, for example `7`, and run it again.

## New words

- **Program**: instructions the computer follows. For example, display a greeting.
- **Compiler**: a program that checks and translates code before it runs.
- **Input**: data the program receives. For example, `7` in the input box.
- **Output**: what the program displays. For example, a line with `Hello`.
- **Error**: a problem that prevents the program from continuing. The message points to where to look.
- **Comment**: a note skipped when the program runs.
