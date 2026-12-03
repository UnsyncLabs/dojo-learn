<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Your first program

A program can display a receipt, record a step, or signal that it has finished. Here you will decide which text appears and where one line ends and the next begins. That precision matters when another program needs to read your output.

## Display text with print()

**String**. Text you can store or display, such as `"Stage"`.

A string is text enclosed in quotes. You can use either single or double quotes as long as you close the string with the same kind you used to open it. Quotes mark the boundaries of the text in your source code. They do not appear in the output. Strings can contain spaces, punctuation, or no characters at all, in which case you have an empty string. Python runs these instructions in the order you write them.

```python run
print("Stage")
print('')
print('Lights ready')
```

Predict before you run: how many lines will the output occupy? Count lines where the cursor advances even though there are no visible letters.

Check the example output.

```text
Stage

Lights ready
```

## Control separators and line breaks

**Call**. An instruction that asks a function to do a job, such as `print("A")`.

**Separator**. The text between two values. With `sep="/"`, a `/` appears between them.

When you pass several strings to `print()`, commas separate them in the code and the function puts a space between them in the output. Use `sep` to choose what goes between two values in the same call. Use `end` to choose what comes after the call's final value. Without an explicit `end`, the function writes a newline. You can also put a line break inside a string using `\n`.

```python run
print("A", "B", sep="/", end=" ")
print("C\nD")
```

Predict before you run: where will the slash and the space appear? Does D land on the first line or the second?

Check the example output.

```text
A/B C
D
```

## Record the purpose in a comment

**Comment**. A note in code that Python ignores, such as `# Available seat`.

Outside quotes, Python ignores everything from `#` through the end of the line. Use a comment to explain why the output has a particular shape. A good comment records a detail that the instruction alone cannot tell you, such as what a symbol on a board represents. Inside a string, the hash is part of the text.

```python run
# The ticket uses a hash to mark a reserved seat.
print("#")
print(".")  # Available seat
```

Predict before you run: which hash reaches the screen? Point out which parts of the last two lines Python treats as text.

Check the example output.

```text
#
.
```

## Common errors

If you write `print("Hello)`, the closing quote is missing. Find it on the indicated line and add it before the closing parenthesis. The message looks like this.

```text
SyntaxError: unterminated string literal (detected at line 1)
```

- A bare word passed to `print()` is looked up as a name. With `print(stage)`, you get `NameError: name 'stage' is not defined`.
- A comma in the code puts a space between values by default. Account for that space when the output calls for a slash with nothing on either side.

## Try it

- Design a three-line theater ticket with a blank line just above the seat number.
- Draw a grid with two rows and use hashes for occupied cells. Leave a comment explaining the convention.

## New words

- **String**. Text you can store or display, such as `"Stage"`.
- **Call**. An instruction that asks a function to do a job, such as `print("A")`.
- **Separator**. The text between two values.
- **Comment**. A note in code that Python ignores, such as `# Available seat`.
