<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Loops and accumulators

A loop lets you process several laps of a race with the same instructions. You can count fast laps, add distances, or stop reading when you see a signal. Work out which values change on each pass and when the work is complete.

## Repeat with for and range

When you know how many times to repeat, use `for` with `range()`. `range(1, 4)` produces 1, 2, and 3. It includes the start and excludes the stop value. With one argument, the range starts at zero. A third argument sets the step. Python assigns each successive number to the name after `for` and runs the indented block again. An empty range runs the block zero times.

```python run
for lap in range(1, 6, 2):
    print(lap)
```

Predict before running: how many numbers will appear? How does the output change if you replace 6 with 5?

## Keep a total with while

`while` checks its condition before every pass. Use it when the decision to repeat depends on the current state. A counter tracks how many times something happened. An accumulator holds a running total. Initialize it before the loop and update it inside as you get each new contribution. In the example, the number of remaining tasks drops after you add a task's duration. If that count starts at zero, the program can still print the accumulator's initial value.

```python run
remaining = 3
total = 0
while remaining > 0:
    total = total + 4
    remaining = remaining - 1
print(total)
```

Predict before running: what is `total` after two passes? What will the program print at the end?

## Skip a pass or leave the loop

`continue` skips the rest of the current pass and moves to the next one. `break` exits the loop and continues with the code after it. In this example, as in some logs, zero marks a discarded reading and a negative number marks the end. To try it, enter `6`, `0`, `-1`, and `50` in the input box, one per line.

```python run
count = 0
for slot in range(4):
    reading = int(input())
    if reading < 0:
        break
    if reading == 0:
        continue
    count = count + 1
print(count)
```

Predict before running: how many readings count? Which input line is left unread?

## Common mistakes

- Initializing the accumulator inside the loop throws away its value from earlier passes.
- `range(1, limit)` stops before `limit`. Try a small range to see which endpoints your program visits.
- A `continue` that skips the update to a `while` condition can leave the loop running indefinitely.

## Try it

- Add distances for five stages, one per line, and count how many exceed 10.
- Read up to four results. Ignore zeros and stop at the first negative number.
