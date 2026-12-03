<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Final project: grade report

Combine decisions, loops, functions, vectors, strings, references, structs and maps in one program.

## The problem

A teacher writes each exam on one line: the student's name and their score. The same name appears several times, once per exam. She wants a report with:

1. One line per student, in alphabetical order: name, whole-number average and letter.
2. A `best` line with the name of the best average.
3. A `passed X of Y` line: how many pass (average of 50 or more) out of how many there are.

The letter uses the scale from unit 4: `A` from 90, `B` from 75, `C` from 50 and `F` below that.

## Step 1: decide the shape of the data

Keep the sum of each student’s scores and their exam count in a struct. Store the structs in a map keyed by name so the report comes out alphabetically.

```cpp
struct Totals {
    int sum = 0;
    int count = 0;
};

std::map<std::string, Totals> totals;
```

The `= 0` gives each field a starting value. That way, when the map creates a new `Totals` for a name it hasn't seen, it starts at zero.

## Step 2: split the work into functions

Give each calculation a name. Use a member function of `Totals` to compute the average and a separate function to turn it into a letter.

## Step 3: build it bit by bit

First write `letterFor`. Next practice summarizing a class with one exam per student. Then group several exams per student and compute their averages. Finally add the letters and summary lines. Test after each step.

## The complete program

This example uses two vectors so you can run it without typing input.

```cpp run
#include <iostream>
#include <map>
#include <string>
#include <vector>

struct Totals {
    int sum = 0;
    int count = 0;

    int average() const {
        return sum / count;
    }
};

char letterFor(int score) {
    if (score >= 90) {
        return 'A';
    } else if (score >= 75) {
        return 'B';
    } else if (score >= 50) {
        return 'C';
    }
    return 'F';
}

int main() {
    std::vector<std::string> names = {"luis", "ana", "luis", "eva", "ana"};
    std::vector<int> scores = {80, 95, 60, 40, 88};
    std::map<std::string, Totals> totals;
    for (int i = 0; i < names.size(); i++) {
        totals[names[i]].sum += scores[i];
        totals[names[i]].count++;
    }
    std::string best = "";
    int bestAverage = -1;
    int passed = 0;
    for (const auto& entry : totals) {
        int avg = entry.second.average();
        std::cout << entry.first << " " << avg << " " << letterFor(avg) << '\n';
        if (avg > bestAverage) {
            best = entry.first;
            bestAverage = avg;
        }
        if (avg >= 50) {
            passed++;
        }
    }
    std::cout << "best " << best << '\n';
    std::cout << "passed " << passed << " of " << totals.size() << '\n';
    return 0;
}
```

Predict before you run: what is `ana`'s average? And `luis`'s? Who is `best`?

```text
ana 91 A
eva 40 F
luis 70 C
best ana
passed 2 of 3
```

Notice three decisions. `bestAverage` starts at -1 so that any average, even 0, beats it. The comparison is `>` and not `>=`: since the map goes in alphabetical order, in a tie the first one stays. And `totals.size()` counts students, not exams.

In the challenges the data arrives from the input. The reading loop changes like this:

```cpp
int n;
std::cin >> n;
for (int i = 0; i < n; i++) {
    std::string name;
    int score;
    std::cin >> name >> score;
    totals[name].sum += score;
    totals[name].count++;
}
```

## Test the edges

Test one student, a class where everyone fails, tied averages and scores of exactly 90, 75 and 50. Also try an average of 89.5, which integer division makes 89.

## Common errors

Calling a member function without `const` through a `const` reference:

```text
main.cpp:12:27: error: passing 'const Totals' as 'this' argument discards qualifiers [-fpermissive]
main.cpp:6:9: note:   in call to 'int Totals::average()'
```

`entry` is `const auto&`, so it only lets you call functions that promise to change nothing. Fix: add `const` after `average()`, as you saw in unit 10.

Integer division by zero has undefined behavior: the program might stop or produce an invalid result. Add a score before averaging a new entry.

Errors with no message: `>=` where `>` belonged in a tie, or an average that should have had decimals. It compiles and runs, but the output doesn't match. Compare your output with the case line by line.

## New words

- **Starting value of a field**: the `= 0` inside a struct. Example: `int sum = 0;`.
- **Edge case**: data at the limit of what is allowed, where errors tend to hide. Example: a score of exactly 50.
- **Building in steps**: adding one part, testing it and only then moving on.
