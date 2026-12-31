<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Find and fix bugs

Debugging means finding out why a program behaves differently from what you expect and checking that the fix works. In a Debug challenge, run the starter as it is and compare what happens with the challenge instructions.

## Recognize three kinds of failure

**The program does not start.** Python checks the syntax before running the instructions. Save this snippet as `status.py` or copy it to the practice desk to see the error.

```python
print("Reading")
print("Done"
```

Look for the file and line in the error message.

```text
  File "status.py", line 2
    print("Done"
         ^
SyntaxError: '(' was never closed
```

Start with the last line of the message and read upward to the location it points to. Here Python finds an opening parenthesis in the second instruction. Even `Reading` stays off the screen until you close that parenthesis.

**The program starts and stops partway through.** This program prints `Reading` and then tries to turn text into an integer.

```python
def read_count(text):
    return int(text)

print("Reading")
count = read_count("two")
print(count)
```

When you run the program in a terminal, the error ends like this. The line number refers to a file named `count.py` containing the code above.

```text
  File "count.py", line 2, in read_count
    return int(text)
ValueError: invalid literal for int() with base 10: 'two'
```

Read from the bottom up. `ValueError` tells you what failed, and `'two'` identifies the data that caused it. The line above shows where the conversion failed. Higher in the full message, you can see where the function was called. Run this version, which catches the exception so the trial can finish. Then change `"two"` to `"2"` and see what changes.

```python run
text = "two"
print("Reading")
try:
    count = int(text)
except ValueError:
    print("ERROR")
else:
    print(count)
```

**The program finishes with the wrong result.** You can still track down a bug when there is no error message. The next program prints a total, but it only gives you the total for a single delivery.

## Trace the failure with a small test

1. **Reproduce it.** The program should add the units from every delivery. A single delivery of `2` gives the right total. Try two deliveries, `2` and `3`. That is the smallest input that reproduces the bug: you get `3` when you should get `5`.
2. **Read the error if one appears.** Start at the bottom, identify the type of error, and work upward to the line and value that explain it. When the program just prints the wrong number, choose a value to trace. Here, trace the total from one iteration to the next.
3. **Inspect the values where you have doubts.** Add a temporary `print` just before and just after the total is updated. Predict what you should see before the second update and run the example.

```python run
deliveries = [2, 3]
total = 0
for units in deliveries:
    print("before:", total, "adding:", units)
    total = units
    print("after:", total)
print(total)
```

Before the second update, the total is `2` and the program is about to add `3` units. Afterward, the total is `3`. The update replaced the previous total.

4. **Change one thing.** Keep the previous total when adding the units from the delivery. With the same values, expect a total of `5` now.
5. **Test again.** Rerun the case that failed and try the other cases. In the example, change the list to `[]` and expect `0`. Then change it to `[2]` and check that the case that already worked still gives `2`.

```python run
deliveries = [2, 3]
total = 0
for units in deliveries:
    total = total + units
print(total)
```

If you are working outside Dojo, the debugger from unit 13 lets you pause before the line you are investigating and inspect the variables.

## Before submitting a challenge

Remove the temporary `print` calls. Dojo compares your output with the output requested in the challenge, and diagnostic lines change that output. Rerun the case that failed and an edge case with just the output you intend to submit.

## Common debugging mistakes

- Editing the first line mentioned by the error without reading the last line. The first line may be a function call. The cause appears farther down.
- Changing several things at once. A single change lets you check whether your prediction holds.
- Testing only the input that failed. A case that already worked helps you spot a new problem introduced by the fix.

## Try it

- In the example that catches `ValueError`, try empty text and then `"0"`. Before running it, write down the lines you expect to see.
- In the delivery example, move the line that initializes the total inside the loop and try a list of three numbers. Find the shortest list that reveals the bug and trace the total with `print`.
