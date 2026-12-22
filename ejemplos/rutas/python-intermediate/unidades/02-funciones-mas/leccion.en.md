<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# More ways to use functions

## Why it matters

Sometimes you know which values a function accepts and want the call to show what each argument means. Other times the number of values changes, or you want to use the same calculation with a rule that can vary. The tools in this lesson cover all three situations.

## Name arguments at the call

A positional argument fills the next available parameter in the order of the definition. With a keyword argument, you write the parameter name alongside the value. You can change the order of keyword arguments. When you combine both forms, put the positional arguments first. Use names when a string of numbers or booleans makes each value's role hard to recognize.

```python run
def trip_cost(days, daily_rate, fee=5):
    return days * daily_rate + fee

print(trip_cost(daily_rate=8, days=2))
print(trip_cost(2, fee=0, daily_rate=8))
```

Predict before you run: which call uses the default value? How much does the cost change when the fee is zero?

## Collect or spread variable numbers of arguments

In a definition, `*args` collects the remaining positional arguments into a tuple, and `**kwargs` collects the remaining keyword arguments into a dictionary. These are conventional names. You can choose names that describe the contents, such as `readings` and `options`. At a call, a star does the complementary job: `*` spreads the collection's items into positional arguments, while `**` passes the string keys and values of a dictionary as keyword arguments.

```python run
def report(*readings, **options):
    baseline = options.get("baseline", 0)
    for reading in readings:
        print(reading - baseline)

samples = [8, 11, 6]
settings = {"baseline": 8}
report(*samples, **settings)
```

Predict before you run: how many readings does the tuple collect? What prints if you call the function with just `*samples`?

## Pass a function to choose a rule

A function is a value you can store in a variable or pass to another function. Writing its name without parentheses hands over the function for later use. A `lambda` defines a small function whose body is a single expression. It automatically returns that expression's result. When a rule needs several statements or deserves a descriptive name, use `def`.

```python run
def transform_pair(pair, transform):
    first, second = pair
    return transform(first), transform(second)

print(transform_pair((3, 7), lambda value: value * 2))
print(transform_pair((3, 7), lambda value: value - 5))
```

Predict before you run: which pair does each call return? Which pair contains a negative value?

## Common mistakes

- Filling the same parameter by position and by name, as in `trip_cost(2, 8, days=3)`, gives `TypeError: trip_cost() got multiple values for argument 'days'`.
- Passing `samples` without the star gives one list argument. Add the star when each reading should be a separate argument.
- Passing the result of calling a function hands over its return value. Pass the function itself if the receiver needs to apply the rule later.

## Try it

- Define a function with a flat fee and a ticket count. Call it with both arguments by name, then change their order.
- Write a function that loops through coordinate pairs and applies a supplied rule to each pair, such as moving the column by one position.
