<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Functions and expressions

**Function**. A named group of instructions. You can call `area` with different dimensions.

When a program repeats a calculation with different data, you can give the calculation a name and call it several times. A function makes clear what values it needs and what it gives back to the caller.

## Declare inputs and output

**Parameter**. The name and type of a value a function expects. In `fn area(width: i32)`, `width` is a parameter.

Write `fn` and the function name, then declare each parameter's type in parentheses. The `->` arrow gives the result type. At the call site, supply arguments in the same order as the parameters. A name like `per_crate` tells you what each argument counts. You can store the result, use it in another calculation, or pass it to `println!`. The definition can appear before or after `main`. The body runs each time you call it.

```rust run
fn capacity(crates: i32, per_crate: i32) -> i32 {
    crates * per_crate
}

fn main() {
    let total = capacity(4, 6);
    println!("{}", total);
    println!("{}", capacity(0, 6));
}
```

Predict before you run: What does each call return? What changes if you pass 1 for the crate count in the second call?

Check the example output.

```text
24
0
```

## Return an expression

**Expression**. Code that produces a value. `3 + 4` produces `7`.

A block's last expression, without a semicolon, gives the block its value. The same rule applies to a function body. To leave early, use `return` with the value you want to give back. An early return is useful for handling a special case, after which you can write the usual calculation. Keep `println!` with the caller if you want to use the result twice or display it in a different format.

```rust run
fn price(tickets: i32) -> i32 {
    if tickets == 0 {
        return 0;
    }
    tickets * 3 + 2
}

fn main() {
    println!("{}", price(0));
    println!("{}", price(4));
}
```

Predict before you run: Which call applies the surcharge of 2? Do both calls reach the final expression?

Check the example output.

```text
0
14
```

## Limit a name's scope

**Scope**. The part of the code where you can use a name. A name from an inner block goes away when you leave it.

A value declared inside a block is available from its declaration through the closing brace. You can store the block's resulting value under a name outside the block. A function also has its own scope. Use parameters to supply the data the function needs from `main`. When reading a calculation, find where each piece of data is declared and look for the final expression. That tells you which values are temporary and which are kept.

```rust run
fn main() {
    let count = 5;
    let total = {
        let fee = 2;
        count * 4 + fee
    };
    println!("{}", total);
}
```

Predict before you run: What does total store? Which name goes out of scope at the end of the block?

Check the example output.

```text
22
```

## Common errors

In a function that promises an `i32`, ending the body with `width * depth;` leaves `()`, the value with no data, as the result. Remove the semicolon to return the product. The message looks like this.

```text
error[E0308]: mismatched types
```

- Using a local name outside its block gives E0425, `cannot find value`. Check where the scope starts and ends.
- Swapping two arguments of the same type compiles. Check the order using different values such as 4 and 6.

## Try it

- Write a function to count the eggs in a mixture of six-egg and twelve-egg cartons.
- Calculate the score over several rounds with a function that doubles the points in the last round.

## New words

- **Function**. A named group of instructions.
- **Parameter**. The name and type of a value a function expects.
- **Expression**. Code that produces a value.
- **Scope**. The part of the code where you can use a name.
