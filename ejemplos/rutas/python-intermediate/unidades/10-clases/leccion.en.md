<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Classes

## Why it matters

A library card for a book holds a code and a count of its loans. When you have many cards, a class brings each card's data and their shared actions together. That lets you update a card and show its state through the same object.

## Give each object its own data

`class` defines a type. Calling that type like a function creates an instance. Python calls `__init__` with the new object and the arguments from the call. The first parameter normally goes by `self` and represents that instance. An assignment like `self.code = code` saves an attribute you can read later with a dot. Here two instances start with the same count and have different codes.

```python run
class BookCard:
    def __init__(self, code):
        self.code = code
        self.loans = 0


first = BookCard("A")
second = BookCard("B")
print(first.code, first.loans)
print(second.code, second.loans)
```

Predict before you run. What code does the second card have? What value does its counter hold?

## Use methods to change state

A method is a function defined in the class that can read and change an instance's attributes. In `first.borrow()` Python passes `first` as `self`. You can call the same method on different instances, and each keeps its own count. A method can also return a value calculated from those attributes. When you call a method that changes state again, it starts from the value saved by the previous call.

```python run
class BookCard:
    def __init__(self, code):
        self.code = code
        self.loans = 0

    def borrow(self):
        self.loans += 1


first = BookCard("A")
second = BookCard("B")
first.borrow()
second.borrow()
first.borrow()
print(first.loans, second.loans)
```

Predict before you run. How many loans will each card have? Which instance does Python pass as `self` in the last call to `borrow`?

## Display each object in a list

`print(item)` asks Python for the instance as text. If you define `__str__`, that method returns the string you want to display. You can build it with an f-string, just as in the formatting unit. A list can hold instances and you can loop through it as usual. To show one card per line, loop through the list and print each object. Printing the whole list uses the debug representation of its elements instead of asking for each object's text with `str()`.

```python run
class BookCard:
    def __init__(self, code):
        self.code = code
        self.loans = 0

    def borrow(self):
        self.loans += 1

    def __str__(self):
        return f"{self.code}: {self.loans}"


items = [BookCard("B"), BookCard("A")]
items[1].borrow()
for item in items:
    print(item)
```

Predict before you run. Which card appears first? How would the output change if the first call to `borrow` used `items[0]`?

## Common mistakes

- If you leave out `self.` when assigning inside `__init__`, you only create a local variable. Reading the attribute later can give `AttributeError: 'BookCard' object has no attribute 'code'`.
- If you omit `self` from a method definition, a call like `item.borrow()` gives a `TypeError` because Python passes one argument to a method that declares zero.
- Return text from `__str__`. If you print inside the method and let it return `None`, Python gives `TypeError: __str__ returned non-string (type NoneType)`.

## Try it

- Create two cards with the same code and record a loan on just one. Check each card's state.
- Store three cards in a list and display their codes ordered by number of loans.
