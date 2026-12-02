<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Lists and indices

A list can hold the tracks for a listening session. You can move tracks around or take one off the schedule. As with strings, each position has an index. With a list, you can also change what's stored as new information comes in.

## Read and replace by position

Square brackets create a list, and commas separate its elements. Write `[]` for an empty list. Use `len()` to check how many elements you have, including any that share the same value. The first index is zero, and index `-1` gives you the last element. Put a valid index on the left of the assignment to replace the value at that position. The length stays the same.

```python run
tracks = ["Rain", "Dawn", "Dawn"]
tracks[1] = "Wind"
print(tracks[0])
print(tracks[-1])
print(len(tracks))
```

Predict before running. Which copy of `"Dawn"` changes? How many tracks are counted at the end?

## Add, remove, and sort

`append()` adds one element at the end. With `insert()`, you pick the position before which the new item goes. Items at or after that position move one place over. `remove()` deletes the first occurrence of a value. `pop()` removes an element by its index and returns it, so you can store it for later. If you leave out the index, `pop()` takes the last element. `sort()` sorts the list in place. It puts numbers in ascending order, and you can loop over the result with `for`.

```python run
scores = [8, 3, 8]
scores.append(5)
scores.insert(1, 2)
scores.remove(8)
last = scores.pop()
scores.sort()
print(last)
for score in scores:
    print(score)
```

Predict before running. Which value does `pop()` remove? What numbers remain after sorting?

## Loop through nested lists

A list can contain other lists. For example, you can represent a stand at a stadium with a list that holds one row of seats per section. In `seats[0][1]`, the first index selects section 0 and the second selects seat 1 within that section. To visit every seat even if the rows have different lengths, loop over the rows first. Inside that loop, a second loop visits the seats in the current row.

```python run
seats = [[0, 1], [], [1, 1, 0]]
print(seats[0][1])
occupied = 0
for row in seats:
    for seat in row:
        occupied = occupied + seat
print(occupied)
```

Predict before running. Does the empty row add anything to the sum? How many seats are occupied across the stand?

## Common mistakes

- Looking up index 3 in a list of three elements raises `IndexError: list index out of range`.
- `remove()` raises `ValueError: list.remove(x): x not in list` when the value is absent. Check membership with `in` first.
- Assigning the result of `sort()` to your variable replaces the list with `None`. Sort first, then read from the list.

## Try it

- Insert a reservation before the second person in a queue and check who ends up last.
- Count the free seats in each section, including a section with no seats.
