<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Your first program

**Console**. The place that shows output as text. In Dojo you see it after clicking Run.

A program that writes to the console gives you a way to check exactly what it did. You'll make small outputs you can check by eye, such as a platform sign or the rows of a seating chart.

## Start in main

**Body**. The instructions inside a block. The braces of `main` surround its body.

Rust starts running a console program in the `main` function. For now, think of `fn main()` as the header that marks the starting point. The braces enclose the body, which runs from top to bottom. End each call that prints a line with a semicolon. Indent the body by four spaces so you can see which instructions belong inside it as you add more. Double quotes mark the text in the source. The console displays the contents without those quotes.

```rust run
fn main() {
    println!("A");
    println!("B");
}
```

Predict before you run: How many lines will appear? What changes if you swap the two calls?

Check the example output.

```text
A
B
```

## Fill placeholders in a message

**Macro**. A special instruction Rust expands when it compiles. `println!` generates the code that displays a line.

**Placeholder**. A slot filled by a value. In `println!("{}", 4)`, the braces are filled with 4.

The exclamation mark in `println!` tells you it is a macro. To get started, use it as an instruction that displays one line. The quoted text can include placeholders written as `{}`. After that text, supply one argument per placeholder, separated by commas. Rust fills the first placeholder with the first argument and continues in order. Spaces inside the quotes become part of the message. Double a brace to print it literally in the format string, as in `{{}}`.

```rust run
fn main() {
    println!("{}:{}", "A", 4);
    println!("{{{}}}", "B");
}
```

Predict before you run: Which characters will surround B? Will there be spaces around the colon?

Check the example output.

```text
A:4
{B}
```

## Spot comments and line breaks

Outside quotes, `//` turns the rest of the line into a comment. Use it to leave a short note about the code's intent. `println!` adds a newline after its message. If you also write `\n` inside the quotes, that newline becomes part of the message. An empty `println!()` call writes a single newline. After a line that has already ended, the empty call leaves a visible blank line before the next text.

```rust run
fn main() {
    // Header and separator
    println!("A");
    println!();
    println!("B\nC");
}
```

Predict before you run: Between which letters will there be a blank line? Which line will contain C?

Check the example output.

```text
A

B
C
```

## Common errors

`println("A");` looks for a function named `println`. Add the `!` to use the `println!` macro. The message looks like this.

```text
error[E0423]: cannot find function `println` in this scope
```

- Two placeholders and one argument give `2 positional arguments in format string, but there is 1 argument`. Count the placeholders from left to right.
- Spaces inside the quotes appear in the output. Compare `A:B` with `A: B` when output must match a format.

## Try it

- Make a sign with two codes and a blank line between them. Count the line breaks before you run it.
- Display two numbers in braces, one per line, and add a comment explaining what they count.

## New words

- **Console**. The place that shows output as text.
- **Body**. The instructions inside a block.
- **Macro**. A special instruction Rust expands when it compiles.
- **Placeholder**. A slot filled by a value.
