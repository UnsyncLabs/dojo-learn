<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Vectors

Until now each variable held a single value. If you have the scores of 30 people, you don't want 30 variables. A **vector** is a variable that holds a row of values of the same type, one after another.

## Creating a vector and reading by index

To use one, add `#include <vector>` at the top. The type of what it holds goes between `< >`: `std::vector<int>` holds whole numbers.

Each value in the vector is an **element**, and each element has a position called its **index**. The first index is 0, not 1.

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {70, 85, 92};
    std::cout << scores[0] << '\n';
    std::cout << scores[2] << '\n';
    scores[1] = 88;
    std::cout << scores[1] << '\n';
    return 0;
}
```

Predict before you run: which three numbers come out?

`scores[1] = 88;` changes the second element. With square brackets you read and you also write.

## size: how many elements there are

`scores.size()` returns how many elements the vector has. With a `for` from 0 up to `size()` you visit every index.

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {70, 85, 92, 60};
    std::cout << "count " << scores.size() << '\n';
    for (int i = 0; i < scores.size(); i++) {
        std::cout << i << ": " << scores[i] << '\n';
    }
    return 0;
}
```

Predict before you run: what is the last index printed?

If a vector has 4 elements, its indices go from 0 to 3. That is why the condition is `i < scores.size()` and not `<=`.

## push_back: adding at the end

A vector can start empty and grow. `push_back(value)` adds an element at the end.

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> squares;
    for (int n = 1; n <= 5; n++) {
        squares.push_back(n * n);
    }
    std::cout << squares.size() << '\n';
    std::cout << squares[4] << '\n';
    return 0;
}
```

Predict before you run: what is `squares.size()`? And `squares[4]`?

This is how you read data from the input: first read how many values come, then put each value into the vector with `push_back`. This piece needs input, so it does not run here:

```cpp
int n;
std::cin >> n;
std::vector<int> values;
for (int i = 0; i < n; i++) {
    int value;
    std::cin >> value;
    values.push_back(value);
}
```

## Range-based for: looping without indices

When you only want to read each element and don't care about its position, the **range-based for** is shorter. Read it as "for each `value` in `scores`".

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {70, 85, 92, 60};
    int total = 0;
    for (int value : scores) {
        total += value;
    }
    std::cout << total << '\n';
    std::cout << total / scores.size() << '\n';
    return 0;
}
```

Predict before you run: which sum and which whole-number average come out?

In each pass, `value` is a **copy** of the element. If you change `value`, the vector does not change. To modify elements, use the `for` with an index and `scores[i] = ...`. Unit 9 shows another way.

## Vectors of other types

The same mold works for any type: `std::vector<double>`, `std::vector<std::string>`, `std::vector<char>`.

```cpp run
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::vector<std::string> names = {"ana", "luis"};
    names.push_back("eva");
    for (std::string name : names) {
        std::cout << name << '\n';
    }
    return 0;
}
```

Predict before you run: in what order do the names come out?

## Common errors

Forgetting `#include <vector>`:

```text
main.cpp:4:10: error: 'vector' is not a member of 'std'
main.cpp:2:1: note: 'std::vector' is defined in header '<vector>'; this is probably fixable by adding '#include <vector>'
```

The compiler doesn't know `std::vector` because the file that defines it is missing. The note tells you the exact fix.

Reading outside the vector. With square brackets, `scores[3]` on a vector of 3 elements gives no error: it returns garbage or the program crashes. If you use `scores.at(3)`, which works like the brackets but checks the index, the program stops with a clear message:

```text
terminate called after throwing an instance of 'std::out_of_range'
  what():  vector::_M_range_check: __n (which is 3) >= this->size() (which is 3)
```

It means: you asked for index 3, but the size is 3, so the last valid index is 2. Check the loop condition (`<`, not `<=`).

Using an index on an empty vector: if you never called `push_back`, the vector has size 0 and no index is valid.

## New words

- **Vector**: a row of values of the same type. Example: `std::vector<int> scores;`.
- **Element**: each value stored in the vector.
- **Index**: the position of an element, starting at 0. Example: `scores[0]`.
- **`size()`**: returns how many elements there are.
- **`push_back`**: adds an element at the end. Example: `scores.push_back(75);`.
- **Range-based for**: a loop that visits each element without an index. Example: `for (int value : scores)`.
- **`at()`**: like the brackets, but stops with a message if the index does not exist.
