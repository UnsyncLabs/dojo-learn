<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Stacks

## Why it matters

When you undo several changes, you recover the most recently saved state first. A stack preserves that order with two simple operations and can also keep track of symbols waiting for a match.

## Work from the top

A stack follows **LIFO** order, last in, first out. Think of stacked trays. You put a tray on top and take trays from that same end. In a Python list, the end can be the top. `append` adds a tray and `pop()` removes and returns the top one. You can inspect the top with `[-1]` when the stack has items. That lookup leaves the stack intact.

```python run
trays = []
trays.append("A")
trays.append("B")
print(trays[-1])
print(trays.pop())
print(trays[-1])
```

Predict before you run. Which tray do you see first? Which remains after removing the top one?

## Name the operations

A `Stack` class can put the list and its operations together. Here, `push` stores the item and `pop` returns `None` when the stack is empty. To undo a change, save the old state just before applying the new one. When you undo, remove and restore the saved state. A second undo can then reach an older state.

```python run
class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if self.items:
            return self.items.pop()
        return None


history = Stack()
color = "A"
for new_color in ["B", "C"]:
    history.push(color)
    color = new_color
for _ in range(2):
    color = history.pop()
    print(color)
```

Predict before you run. What state does each removal return? What would have to happen to see `C` again after undoing?

## Match pending parentheses

Each opening parenthesis stays pending until its closing parenthesis appears. A stack lets you close the most recent opening first. A closing parenthesis with an empty stack makes the sequence invalid at that point. If openings remain on the stack at the end, some closings are missing. You can apply the same idea to several delimiter types by checking that each closing symbol matches the type on top.

```python run
def is_balanced(text):
    pending = []
    for symbol in text:
        if symbol == "(":
            pending.append(symbol)
        elif pending:
            pending.pop()
        else:
            return False
    return not pending


print(is_balanced("(())"))
print(is_balanced("())("))
```

Predict before you run. The two strings contain the same number of opening and closing parentheses. At which character do you detect the problem in the second string?

A list is usually enough for a stack used locally. A class lets you expose operations with names and rules that fit your program. These costs apply to a stack backed by a Python list.

| Operation | Cost |
| --- | --- |
| Add or remove at the top | Amortized O(1) |
| Inspect the top | O(1) |
| Find an item without its position | O(n) in the worst case |

Amortized means the cost is spread over many operations. A single operation can take O(n) if the list has to resize and copy elements.

## Common mistakes

- Removing index 0 while new items go at the end. That takes out the oldest item first.
- Calling `pop()` on an empty list. Python raises `IndexError: pop from empty list`.
- Saving the state after changing it. Undo restores the state you already had.
- Only checking for leftover openings at the end. A premature closing parenthesis already made the expression invalid.

## Try it

- Simulate three size changes and two undo commands, and print the size after each command.
- Adapt the example to check square brackets too and try `([)]`.
