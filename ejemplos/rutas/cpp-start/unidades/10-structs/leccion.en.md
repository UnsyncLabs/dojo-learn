<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Structs

A student has a name and a score. A product has a name, a price and a quantity. Until now you would have kept those values in loose variables or in separate vectors. A **struct** lets you create your own type that groups several related values.

## Defining a struct and using its fields

You write `struct`, a name and, between braces, the data it carries. Each piece of data is a **field**. The struct is defined outside `main`, at the top, and ends with `;` after the brace.

```cpp run
#include <iostream>
#include <string>

struct Student {
    std::string name;
    int score;
};

int main() {
    Student s;
    s.name = "Ana";
    s.score = 87;
    std::cout << s.name << " " << s.score << '\n';
    return 0;
}
```

Predict before you run: which line comes out?

`Student` is now a type, like `int`. `Student s;` creates a variable of that type, and the dot takes you to each field: `s.name`, `s.score`.

## Creating with braces

You can give all the fields at once, between braces and in the same order you defined them.

```cpp run
#include <iostream>
#include <string>

struct Point {
    int x;
    int y;
};

int main() {
    Point a{2, 3};
    Point b{-1, 5};
    std::cout << a.x + b.x << " " << a.y + b.y << '\n';
    return 0;
}
```

Predict before you run: which two numbers come out?

## Structs and functions

A struct is passed to a function like any other value. If it is only read, use `const &`, as you saw in unit 9. A function can also return a whole struct.

```cpp run
#include <iostream>
#include <string>

struct Student {
    std::string name;
    int score;
};

void show(const Student& s) {
    std::cout << s.name << ": " << s.score << '\n';
}

Student withBonus(Student s, int bonus) {
    s.score = s.score + bonus;
    return s;
}

int main() {
    Student ana{"Ana", 80};
    Student better = withBonus(ana, 5);
    show(ana);
    show(better);
    return 0;
}
```

Predict before you run: does `ana`'s score change?

## Vectors of structs

This is where structs shine: a `std::vector<Student>` is a list of students, each with all their data together.

```cpp run
#include <iostream>
#include <string>
#include <vector>

struct Student {
    std::string name;
    int score;
};

int main() {
    std::vector<Student> group;
    group.push_back({"Ana", 87});
    group.push_back({"Luis", 92});
    group.push_back({"Eva", 78});
    Student best = group[0];
    for (const Student& s : group) {
        if (s.score > best.score) {
            best = s;
        }
    }
    std::cout << best.name << '\n';
    return 0;
}
```

Predict before you run: who has the best score?

## Member functions

A struct can also carry functions inside it. A **member function** uses the struct's fields directly, without receiving them as parameters, and is called with the dot: `r.area()`.

```cpp run
#include <iostream>

struct Rectangle {
    int width;
    int height;

    int area() const {
        return width * height;
    }

    void grow(int amount) {
        width += amount;
        height += amount;
    }
};

int main() {
    Rectangle r{3, 4};
    std::cout << r.area() << '\n';
    r.grow(1);
    std::cout << r.area() << '\n';
    return 0;
}
```

Predict before you run: which two areas come out?

The `const` after `area()` promises that this function only reads the fields. Put it on functions that change nothing: that way they can also be called on a `const Student&`. `grow` changes fields, so it has no `const`.

## Common errors

Forgetting the `;` after the struct's closing brace:

```text
main.cpp:6:2: error: expected ';' after struct definition
    6 | }
      |  ^
      |  ;
```

The compiler tells you where it is missing and what is missing. It is the only place in this route where a closing brace takes a `;`.

Using a field that doesn't exist:

```text
main.cpp:10:20: error: 'struct Point' has no member named 'z'
```

`Point` only has `x` and `y`. It is usually a typo: check how you spelled the field in the definition.

Giving the values between braces in another order: `Student s{87, "Ana"}` doesn't compile, because the first field is a text. The order inside the braces follows the order of the definition.

## New words

- **Struct**: your own type that groups several values. Example: `struct Point { int x; int y; };`.
- **Field**: each piece of data inside a struct. Example: `score`.
- **Dot operator**: reaches a field or function of the struct. Example: `s.name`.
- **Member function**: a function defined inside the struct. Example: `r.area()`.
- **`const` on a member function**: promises the function doesn't change the fields.
