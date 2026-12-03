<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Before you code

## Give two instructions

A **program** is a list of instructions the computer follows literally, like a recipe. In this example, the first instruction displays `Hello` and the second displays `Dojo`. Change a letter and the text on screen changes.

```python run
print("Hello")
print("Dojo")
```

Predict before you run: which of the two words will appear first?

Python uses an **interpreter**, a program that can read and run your instructions. Dojo starts it when you click **Run**. Each `print()` displays one line. Double quotes enclose the text you want to show. Parentheses surround the information you give to `print`. Unit 1 explains how to control what appears on screen.

## Give your program some data

**Output** is what the program displays, like the two lines in the first example. **Input** is what your program receives, like a number you type.

For this example, type `7` in the input box before you click **Run**. The output is one line with `7`.

```python run
number = int(input())
print(number)
```

Predict before you run: what would appear if you typed `-3`?

`input()` reads one line of text. `int()` converts it into an integer, a number with no fractional part. `number` is the name that holds that number so you can display it later. Unit 3 practices reading input step by step.

## Read the first error

An **error** is a problem that stops the program or prevents it from starting. Look at this version with one character missing:

```python
print("Hello"
```

Look for the filename and line number in the message. Then read the description and see where the `^` points. Sometimes you need to fix the end of the previous line.

```text
File "main.py", line 1
SyntaxError: '(' was never closed
```

The message tells you a parenthesis was left open. The line starting with `File` names the file and points to line 1. Add `)` after the closing quote. Run it again to check the fix.

## Practice in Dojo

1. Read the example and predict what it will display.
2. Click **Try in the practice desk** to copy the example to the editor. Click **Run** and compare the output to your prediction.
3. Change the text or number in the editor and try again.
4. Open a challenge and follow the numbered steps in the starter code. **Comments** are notes for you, so the computer skips them. They begin with `#`.
5. If you get stuck, read a **hint**. Dojo tests your challenge code with several inputs. Match the words, capitalization, and line count the challenge asks for.

## Common errors

```text
ValueError: invalid literal for int() with base 10: 'seven'
```

The input `seven` is text that `int()` cannot convert. Enter digits, for example `7`, and run it again.

## New words

- **Program**: instructions the computer follows. For example, display a greeting.
- **Interpreter**: a program that reads and runs Python code.
- **Input**: data the program receives. For example, `7` in the input box.
- **Output**: what the program displays. For example, a line with `Hello`.
- **Error**: a problem that prevents the program from continuing. The message points to where to look.
- **Comment**: a note skipped when the program runs.
