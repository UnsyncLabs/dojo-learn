<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Structs and methods

A reservation has several pieces of data that belong together. A struct gives them names, and its methods keep the calculations that use those fields in one place.

## Name each field

Declare a type with `struct` and write a name and type for each field. Make a value of that type with braces, giving each field a value. The order in the literal can change because the names tell Rust which field you are filling. Access one with a dot. Type names usually start with a capital letter, as in `Booking`. Fields follow variable naming conventions, as in `nightly_rate`.

```rust run
struct Booking {
    nights: i32,
    nightly_rate: i32,
}

fn main() {
    let booking = Booking { nightly_rate: 7, nights: 3 };
    println!("{} {}", booking.nights, booking.nightly_rate);
}
```

Predict before running. Which order do the values appear in, and what determines that order?

## Borrow a value in a method

An `impl Booking` block adds operations to the type. A method whose first parameter is `&self` borrows the booking it is called on. It can read fields through `self`, and the caller can still use the booking. The dot in `booking.total()` picks the value to borrow as `self`. Pass any additional parameters inside the parentheses.

```rust run
struct Booking {
    nights: i32,
    nightly_rate: i32,
}

impl Booking {
    fn total(&self) -> i32 {
        self.nights * self.nightly_rate
    }
}

fn main() {
    let booking = Booking { nights: 3, nightly_rate: 7 };
    println!("{} {}", booking.total(), booking.nights);
}
```

Predict before running. What total prints? How many nights are stored after the call?

## Construct, then update

Call an associated function without a receiver using the type name and `::`. A constructor is an associated function that creates an instance. It is often called `new` and can refer to the type of its `impl` block as `Self`. If a parameter name matches a field, write it once in the literal. A method with `&mut self` can update the instance later. To call it, make the binding that owns the value mutable.

```rust run
struct Counter {
    count: i32,
}

impl Counter {
    fn new(count: i32) -> Self {
        Self { count }
    }

    fn add(&mut self, amount: i32) {
        self.count += amount;
    }
}

fn main() {
    let mut counter = Counter::new(2);
    counter.add(3);
    counter.add(1);
    println!("{}", counter.count);
}
```

Predict before running. What value is stored when the counter is created? What changes on each call?

## Common mistakes

- Leaving a field out of a literal gives E0063, `missing field`. Check the fields declared on the type.
- Use a mutable borrow to update a field inside a method. With `&self`, Rust can report E0594, `cannot assign to`.
- Call a constructor as `Type::new(...)`. A dot looks for a method on an existing value.

## Try it

- Model a frame's width and height and calculate its perimeter with a method.
- Build a counter that starts at zero and subtracts each time you remove a token.
