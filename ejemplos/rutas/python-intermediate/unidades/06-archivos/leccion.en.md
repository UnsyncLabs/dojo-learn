<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Files

## Why it matters

A list keeps data while a program is running. A file lets you read that data again later in the program or in a separate run. Here you will write to the current folder, then reopen the file to work with the saved text.

## Open and close files with `with`

`open` gives you an object representing the open file. Use it in a `with` block: Python closes the file when the block ends, even if an error occurs. Mode `w` opens for writing and clears any previous contents. Closing it saves what you wrote. Open it again in mode `r` to read from the beginning. Specify `encoding="utf-8"` both times so accented characters come back the same.

```python run
with open("menu.txt", "w", encoding="utf-8") as file:
    file.write("café\nté\n")

with open("menu.txt", "r", encoding="utf-8") as file:
    print(file.read(), end="")
```

Predict before you run: How many lines appear? If you run the example twice, how many entries will the file contain?

## Append and read one line at a time

Mode `a` writes at the end and preserves the existing contents. Use `w` to start a new list and `a` to add more entries to it. `write()` writes the string it receives, so include `\n` to separate lines. Looping over a file gives you one line at a time, usually with its final newline attached. Use `rstrip("\n")` to remove that newline while preserving spaces that belong to the data. The loop reads as it goes, so there is no need to load the entire file at once.

```python run
with open("scores.txt", "w", encoding="utf-8") as file:
    file.write("8\n6\n")

with open("scores.txt", "a", encoding="utf-8") as file:
    file.write("9\n")

with open("scores.txt", "r", encoding="utf-8") as file:
    for position, line in enumerate(file, start=1):
        score = line.rstrip("\n")
        print(f"{position}: {score}")
```

Predict before you run: What position does 9 get? What remains in the file if you change the second open to mode `w`?

## Represent the filename with Path

`Path` from the standard library represents a path. Creating the object leaves the file unopened. If you supply just a name such as `"stock.txt"`, the path is relative to the current folder when you use it. You can pass it to `open()` or call the path's own `open()` method. Keeping the path in a variable makes it easy to use the same file for writing and reading.

```python run
from pathlib import Path

path = Path("stock.txt")
with path.open("w", encoding="utf-8") as file:
    file.write("4\n7\n")

with path.open("r", encoding="utf-8") as file:
    print(sum(int(line) for line in file))
```

Predict before you run: What total is printed? What would the total be if you wrote an empty string?

## Common mistakes

- Reading a file you have yet to create can raise `FileNotFoundError`. Check the name and open it for writing before reading it.
- Using the closed object after the block raises `ValueError: I/O operation on closed file.` Put the operation inside the appropriate block.
- If you write two values without a newline between them, they run together. If you print a line with `print(line)`, you may add a newline to the one it already carries.

## Try it

- Write three titles to a file. Reopen it and print only those longer than five characters, excluding the newline.
- Save two lines of a grocery list, add another in mode `a`, and print how many lines the file contains.
