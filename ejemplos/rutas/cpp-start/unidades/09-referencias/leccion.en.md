<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# References

In C++, when you pass a value from one place to another, a **copy** is usually made. This unit explains when that happens, why sometimes you don't want it, and how to avoid it with references.

## Copying is the default

```cpp run
#include <iostream>

int main() {
    int a = 5;
    int b = a;
    b = 99;
    std::cout << a << " " << b << '\n';
    return 0;
}
```

Predict before you run: what is `a` at the end?

`int b = a;` creates a new box with a copy of the 5. Changing `b` doesn't touch `a`.

## A reference is another name

A **reference** is a second name for a variable that already exists. You declare it with `&` after the type. It doesn't create a new box: both names point to the same box.

```cpp run
#include <iostream>

int main() {
    int a = 5;
    int& r = a;
    r = 99;
    std::cout << a << " " << r << '\n';
    return 0;
}
```

Predict before you run: and now, what is `a`?

## Pass by value: the function gets a copy

In unit 6 the parameters were copies. That is called **pass by value**. If the function changes its parameter, the original never finds out.

```cpp run
#include <iostream>

void addBonus(int score) {
    score = score + 10;
}

int main() {
    int score = 70;
    addBonus(score);
    std::cout << score << '\n';
    return 0;
}
```

Predict before you run: does 70 or 80 come out?

## Pass by reference: the function changes the original

If you add `&` to the parameter, the function receives a reference to the caller's variable. That is **pass by reference**: whatever the function changes, changes outside too.

```cpp run
#include <iostream>

void addBonus(int& score) {
    score = score + 10;
}

int main() {
    int score = 70;
    addBonus(score);
    std::cout << score << '\n';
    return 0;
}
```

Predict before you run: and now?

Only one character changed, the `&`. Use it when the function must modify something, or when you need to give back more than one result: `return` gives back only one, but you can write the others into reference parameters.

## const &: no copy and no changes

Copying an `int` is cheap. Copying a vector with a million elements is not. When a function only needs to **read** a large vector or text, pass it as `const std::vector<int>&`. The `&` avoids the copy and `const` promises the function won't change it; if you try, the compiler stops you.

```cpp run
#include <iostream>
#include <vector>

int sum(const std::vector<int>& values) {
    int total = 0;
    for (int value : values) {
        total += value;
    }
    return total;
}

int main() {
    std::vector<int> scores = {70, 85, 92};
    std::cout << sum(scores) << '\n';
    return 0;
}
```

Predict before you run: which sum comes out?

Rule of thumb: `int`, `double`, `char` and `bool` by value; vectors and texts by `const &` if they are only read, and by `&` if the function changes them.

## Range-based for with a reference

In unit 7 you saw that in `for (int value : scores)` each `value` is a copy. With `int&` each pass works on the real element, so you can change it.

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {70, 85, 92};
    for (int& value : scores) {
        value = value + 5;
    }
    for (int value : scores) {
        std::cout << value << '\n';
    }
    return 0;
}
```

Predict before you run: which three numbers come out?

## A note on pointers

C++ has another similar tool, **pointers** (`int*`), which store the address of a variable in memory. They are older and easier to misuse. You don't need them in this route: references cover everything you will do.

## Common errors

Passing a plain number to an `int&` parameter:

```text
main.cpp:8:12: error: cannot bind non-const lvalue reference of type 'int&' to an rvalue of type 'int'
main.cpp:3:18: note: initializing argument 1 of 'void addOne(int&)'
```

A reference needs a variable to point to, and `addOne(5)` only gives it a number. Fix: store the value in a variable and pass that, or remove the `&` if the function doesn't need to change anything.

Changing something you received as `const &`:

```text
main.cpp:4:11: error: assignment of read-only reference 'limit'
```

You promised with `const` that you wouldn't change it. Fix: remove `const` if it really must change, or work on a copy.

Forgetting the `&` when the function must modify: it compiles with no warnings, but the change is lost when the function ends. If a value "doesn't change", check the `&`.

## New words

- **Copy**: a new box with the same value. Changing it doesn't touch the original.
- **Reference**: another name for a variable that already exists. Example: `int& r = a;`.
- **Pass by value**: the function gets a copy. Example: `void f(int n)`.
- **Pass by reference**: the function gets the original variable. Example: `void f(int& n)`.
- **`const &`**: a read-only reference, with no copy. Example: `const std::vector<int>& values`.
- **Pointer**: stores the address of a variable. You won't use it in this route.
