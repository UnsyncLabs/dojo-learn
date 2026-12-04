<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Conditionals and loops

A shop can apply a pricing rule, and a scoreboard can count rounds using the same instructions each time. In this unit you choose what to do and control how often it happens.

## Choose a value with if

**Block**. A group of instructions inside braces. The block after an `if` runs only if its condition is true.

A condition such as `minutes <= 30` produces a `bool`. With `if`, Rust runs a block when its condition is true. Use `else if` to check another condition and `else` to cover the remaining cases. When you store the result of an `if`, every branch must produce the same type. The branch's final expression gives the value and has no semicolon. Include the boundary in the comparison if the offer includes it.

```rust run
fn main() {
    let minutes = 30;
    let price = if minutes <= 30 { 2 } else { 5 };
    println!("{}", price);
}
```

Predict before you run: What is the price at exactly 30? What is it if you change the value to 31?

Check the example output.

```text
2
```

## Repeat until a condition changes

**Stopping condition**. A rule for when to leave. You can use `break` when a counter reaches zero.

Use `while` when you can check before each pass whether there is work left. If the condition starts out false, the body runs zero times. A `loop` always enters and starts another pass after it reaches the end of the body. Put a `break` where you want to leave once the stopping condition is met. In both cases, identify what changes each pass. A counter that never changes can keep the program repeating indefinitely.

```rust run
fn main() {
    let mut remaining = 3;
    while remaining > 0 {
        println!("{}", remaining);
        remaining = remaining - 1;
    }
    loop {
        if remaining == 2 {
            break;
        }
        remaining = remaining + 1;
    }
    println!("{}", remaining);
}
```

Predict before you run: Does the countdown print zero? What is the counter when the second loop exits?

Check the example output.

```text
3
2
1
2
```

## Walk a range and accumulate with for

**Range**. A sequence with boundaries. `1..4` visits 1, 2, and 3.

With `for` and a range, the range gives you each pass's value. `1..4` visits 1, 2, and 3. To include the upper bound, write `1..=4`. When the start exceeds the end of these ranges, there are no passes. Declare a mutable accumulator outside the loop to keep a running total. Each pass starts with the total left by the previous one. Use the recipe from unit 2 if the bounds come from input.

```rust run
fn main() {
    let mut total = 0;
    for step in 1..=4 {
        total = total + step;
    }
    println!("{}", total);
}
```

Predict before you run: What is the sum with the end included? What does the range without the equals sign give?

Check the example output.

```text
10
```

## Common errors

In `if true { 5 } else { "free" }`, one branch yields an integer and the other yields text. If the result is an integer price, change the second branch to `0`. The message looks like this.

```text
error[E0308]: `if` and `else` have incompatible types
```

- Using `=` where you meant to compare gives you an assignment. Use `==` to test equality.
- To count through an inclusive limit, check the range's final value. With `..` the endpoint is excluded.

## Try it

- Display a different code for a score below 10, exactly 10, or above 10.
- Read an integer from 0 through 20 and add the positive even numbers up through that limit.

## New words

- **Block**. A group of instructions inside braces.
- **Stopping condition**. A rule for when to leave.
- **Range**. A sequence with boundaries.
