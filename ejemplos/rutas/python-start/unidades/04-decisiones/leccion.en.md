<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Booleans and conditionals

**Condition**. A question with a true or false answer. For example, is `level >= 8`?

A program can change its response depending on the values it receives. It might choose a signal based on a water level or check two requirements for entry. Here you will turn rules like those into code you can test.

## Compare values

**Boolean**. A truth value. `8 > 3` has the value `True`.

A comparison produces a Boolean value, either `True` or `False`. Use `==` to ask if two values are equal and `!=` to ask if they differ. The operators `<` and `>` exclude the boundary. Use `<=` and `>=` to include it. If a rule says “at least eight,” compare the number to eight with the operator that includes the boundary. While testing, you can print the Boolean result to see how your rule is interpreted.

```python run
points = 8
print(points == 8)
print(points > 8)
print(points >= 8)
```

Predict before you run: which of the three comparisons gives a different result from the other two?

Check the example output.

```text
True
False
True
```

## Combine requirements

Use `and` to require both conditions, `or` to accept either or both, and `not` to reverse a condition. Give Boolean values clear names so you can read a combined rule aloud. Use parentheses to show which parts belong together. In the example, someone needs either a regular pass or a guest pass, but neither pass grants access while the entrance is blocked.

```python run
has_pass = False
has_guest_pass = True
blocked = False
print((has_pass or has_guest_pass) and not blocked)
```

Predict before you run: is access granted? What changes if `blocked` becomes `True`?

Check the example output.

```text
True
```

## Choose a branch

**Branch**. A path the code takes based on a condition. `else` covers the remaining cases.

**Indentation**. Spaces at the start of a line. Four spaces mark an instruction inside a top-level `if`.

`if` checks the first condition. If it is false, Python moves on to the next `elif`, if there is one. Only the first branch with a true condition runs. If none match, Python runs `else` when you provide one. A colon ends each header, and indentation tells Python which instructions belong to that branch. When classifying values by increasing thresholds, check whether a broad condition could prevent you from reaching a more specific one.

```python run
level = 12
if level >= 12:
    print("H")
elif level >= 6:
    print("M")
else:
    print("L")
```

Predict before you run: which letter appears? What would change if you checked the threshold of 6 first?

Check the example output.

```text
H
```

## Common errors

`if level = 12:` tries to store a value where Python expects a question. Use `==` to check whether the value is 12. The message looks like this.

```text
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?
```

- If the first instruction lines up with its `if`, you will see `IndentationError: expected an indented block`.
- Try the exact threshold. `>` and `>=` can agree on every value you try except the one on the boundary.

## Try it

- Classify a measurement into three bands and test both boundaries.
- Decide whether a door should open given two kinds of permission and a closure signal.

## New words

- **Condition**. A question with a true or false answer.
- **Boolean**. A truth value.
- **Branch**. A path the code takes based on a condition.
- **Indentation**. Spaces at the start of a line.
