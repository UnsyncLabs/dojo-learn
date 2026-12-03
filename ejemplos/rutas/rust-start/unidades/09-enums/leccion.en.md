<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Enums and match

**Enum**. A type that specifies alternatives. A delivery can be pending or complete.

A delivery can be pending, on the way, or received. An enum gives these alternatives one type and lets you decide what to do with each one.

## Name the alternatives

**Variant**. One alternative of an enum. `Delivery::Pending` is a variant.

**Pattern**. A shape Rust checks to select a branch. `Delivery::Pending` can be a branch's pattern.

Declare an `enum` and list its variants inside braces. To make a value, pick one variant using the type name and `::`. Each arm of a `match` has a pattern on the left of `=>` and an expression on the right. Rust tries patterns from top to bottom and uses the first matching arm. A `match` is an expression, so you can store its result when all arms return the same type.

```rust run
enum Signal {
    Stop,
    Go,
}

fn main() {
    for signal in [Signal::Go, Signal::Stop] {
        let label = match signal {
            Signal::Stop => "0",
            Signal::Go => "1",
        };
        println!("{}", label);
    }
}
```

Predict before you run: Which arm matches on the first pass? Which two numbers print?

Check the example output.

```text
1
0
```

## Store data in some variants

A variant can hold values. Put their types in parentheses in the declaration and put the values in parentheses when creating it. A matching pattern can name the stored value so you can use it inside that arm. A `match` must cover every possibility. The pattern `_` accepts anything left over, but listing variants individually lets the compiler remind you to add an arm when the type grows. Each alternative can have its own rule.

```rust run
enum Coupon {
    None,
    Fixed(i32),
    Double(i32),
}

fn discount(coupon: Coupon) -> i32 {
    match coupon {
        Coupon::None => 0,
        Coupon::Fixed(value) => value,
        Coupon::Double(value) => value * 2,
    }
}

fn main() {
    println!("{}", discount(Coupon::None));
    println!("{}", discount(Coupon::Fixed(3)));
    println!("{}", discount(Coupon::Double(3)));
}
```

Predict before you run: Which result differs from the stored value? What does the variant without data return?

Check the example output.

```text
0
3
6
```

## Pull out one variant with if let

Use `if let` when you want a block to run only if a pattern matches. The pattern goes on the left and the value you are examining goes on the right of the equals sign. The binding for the inner data lives inside the block. Add `else` if every remaining case should do the same thing. In a vector, each item has the same enum type and may hold a different variant.

```rust run
enum Round {
    Bonus(i32),
    Empty,
}

fn main() {
    let rounds = vec![Round::Bonus(4), Round::Empty, Round::Bonus(3)];
    let mut total = 0;
    for round in rounds {
        if let Round::Bonus(value) = round {
            total += value;
        }
    }
    println!("{}", total);
}
```

Predict before you run: How many times does the block run? Where does the accumulator end up?

Check the example output.

```text
7
```

## Common errors

If the enum has `Pending` and `Done` and you cover only `Pending`, the compiler names the omitted variant. Add a branch for `Delivery::Done`. The message looks like this.

```text
error[E0004]: non-exhaustive patterns: `Delivery::Done` not covered
```

- Using the data from a variant outside its arm or block can cause E0425, `cannot find value`. The name is available where the pattern matches.
- Putting `_` first hides the later patterns. Put the catch-all last.

## Try it

- Represent a waiting delivery and one on the way that holds the remaining distance.
- Add up forward distances on a route and skip the variants representing stops.

## New words

- **Enum**. A type that specifies alternatives.
- **Variant**. One alternative of an enum.
- **Pattern**. A shape Rust checks to select a branch.
