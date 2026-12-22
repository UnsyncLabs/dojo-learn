<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Exceptions in depth

## Why it matters

When one reading arrives damaged, you may be able to continue with the next one. If the file that holds all the readings fails, you may need to stop. Exceptions let you decide who detects each problem and who knows how to handle it.

## Raise an error when a value breaks a rule

You already know the `ValueError` that `int()` raises when it receives text like `"cloud"`. A successful conversion can still yield a value your program rejects. If a capacity must be between zero and ten, `raise` stops the function when that rule is broken. You can declare an exception of your own that inherits from `Exception` so the caller can distinguish this problem from other errors. A class definition with just `pass` is enough to start.

```python run
class CapacityError(Exception):
    pass


def read_capacity(text):
    capacity = int(text)
    if not 0 <= capacity <= 10:
        raise CapacityError(capacity)
    return capacity


for text in ("0", "11", "?"):
    try:
        print(read_capacity(text))
    except CapacityError:
        print("RANGE")
    except ValueError:
        print("NUMBER")
```

Predict before you run. What prints for zero? Which of the three strings become integers?

## Put success in else and cleanup in finally

The `else` block runs when `try` reaches its end without raising an exception. Keep the operation whose failure you want to catch inside `try`. When you move later work into `else`, errors from that work fall outside that `except`. The `finally` block runs on the way out, whether an exception occurred or the code finished normally. Use it to release a resource or mark the end of an attempt, even when the error needs to travel further.

```python run
for text in ("4", "?"):
    try:
        points = int(text)
    except ValueError:
        print("INVALID")
    else:
        print(points + 1)
    finally:
        print("END")
```

Predict before you run. How many times will you see `END`? On which pass does the code add one point?

## Add context and let the caller decide

Sometimes a function knows what a value means but has no way to decide what to do when it fails. Use `raise ... from error` to turn a conversion `ValueError` into your own error. Python keeps the original cause available for debugging. If you catch an error to record where it happened and want it to continue as it was, use `raise` by itself inside `except`. The example re-raises the error from the function and handles it in the outermost block.

```python run
class ReadingError(Exception):
    pass


def parse_reading(text):
    try:
        return int(text)
    except ValueError as error:
        raise ReadingError(text) from error


def show_reading(text):
    try:
        value = parse_reading(text)
    except ReadingError:
        print("PARSE")
        raise
    print("Reading:", value)


try:
    show_reading("?")
except ReadingError:
    print("SKIP")
```

Predict before you run. Does the line with `Reading:` appear? Which class does the final `except` catch?

## Common mistakes

- Without an active exception to handle, a bare `raise` produces `RuntimeError: No active exception to reraise`.
- An `except Exception` also catches programming errors such as `NameError`. Catch the type you know how to handle.
- A `return` inside `finally` can suppress a pending exception. Keep cleanup in that block and return the result through another path.

## Try it

- Validate a board position where zero is allowed and the board size itself is out of range.
- Loop through three readings, including an invalid one, and count successful readings and total attempts separately.
