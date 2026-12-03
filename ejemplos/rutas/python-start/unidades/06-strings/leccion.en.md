<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Strings and slicing

**Character**. An individual part of a string, such as the letter A in `"AB"`.

Travel codes, labels, and filenames can store information in their text. You might pull out a section, compare two labels with different capitalization, or count how often a character appears. First decide whether you need one character, a slice, or the entire string.

## Read positions and slices

**Index**. A position number. `"AB"[0]` selects `"A"`.

**Slice**. A stretch of a string or collection. `"AB"[:1]` takes its first character.

An index selects one character. Index 0 points to the first character and index -1 points to the last. A slice such as `text[start:stop]` starts at `start` and ends just before `stop`. Leave out the start to begin at the beginning. Leave out the stop to go all the way to the end. Negative bounds count back from the end. Slicing clips bounds that reach beyond the string. An individual index that is out of bounds raises an error.

```python run
code = "AB317"
print(code[0])
print(code[-1])
print(code[2:4])
print(code[-2:])
```

Predict before you run: which digits does the third output line select? What prints when you ask for everything from the second-to-last position onward?

Check the example output.

```text
A
7
31
17
```

## Clean and search text

**Method**. An operation you call on a value using a dot. `"ab".upper()` produces `"AB"`.

`strip()` returns a string without surrounding whitespace. `lower()` gives you lowercase text, and `upper()` gives you uppercase text. These methods produce a new value. Store it in a variable if you need to use it again. Use `in` to check whether a string contains a consecutive piece of text. The search is case-sensitive, so you can normalize both sides before checking.

```python run
label = "  NORTH Gate  "
clean = label.strip().lower()
print(clean)
print("gate" in clean)
print("gate" in label)
```

Predict before you run: does the space between the two words survive? Which of the two searches finds the substring?

Check the example output.

```text
north gate
True
False
```

## Walk through the characters

A `for` loop gives you one character at a time in the order it appears. That lets you count matches without tracking positions. In the example, the string `"aeiou"` acts as a group of allowed characters. Increase the count only when the current character belongs to that group. Converting to lowercase makes uppercase vowels count as well. An empty string leaves the counter at its initial value.

```python run
word = "Radio"
count = 0
for letter in word.lower():
    if letter in "aeiou":
        count = count + 1
print(count)
```

Predict before you run: how many letters count? If you change the word to `"RADIO"`, does that number change?

Check the example output.

```text
3
```

## Common errors

`""[0]` asks for a character that does not exist in empty text. For up to one character, use `text[:1]`, which can return empty text. The message looks like this.

```text
IndexError: string index out of range
```

- Calling `strip()` on its own leaves the stored value as it was. Use the result of the call.
- A slice excludes its right endpoint. Try it on a short label whose last character you can recognize.

## Try it

- Extract the last two characters of a code even if it has fewer than two.
- Count occurrences of a letter in a title, regardless of capitalization.

## New words

- **Character**. An individual part of a string, such as the letter A in `"AB"`.
- **Index**. A position number.
- **Slice**. A stretch of a string or collection.
- **Method**. An operation you call on a value using a dot.
