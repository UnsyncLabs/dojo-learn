<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Maps

In a vector you look things up by position: `scores[2]`. But often you want to look up by name: "what score does Ana have?". A **map** stores pairs of a **key** and a **value**, and lets you reach the value from its key, like a dictionary: you look up the word and find its definition.

## Keys and values

Add `#include <map>`. Two types go between `< >`: the key's type and the value's type. `std::map<std::string, int>` pairs texts with whole numbers.

```cpp run
#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> ages;
    ages["ana"] = 20;
    ages["luis"] = 34;
    ages["ana"] = 21;
    std::cout << ages["ana"] << '\n';
    std::cout << ages.size() << '\n';
    return 0;
}
```

Predict before you run: how old is `ana`? How many pairs are there?

Each key appears only once. If you assign to a key that already exists, you change its value; no second pair is created.

## Looping over a map in order

A range-based for visits every pair, and always in key order: alphabetical for texts, smallest to largest for numbers. The order you put them in doesn't matter.

```cpp run
#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> stock;
    stock["pear"] = 4;
    stock["apple"] = 10;
    stock["melon"] = 1;
    for (const auto& entry : stock) {
        std::cout << entry.first << " " << entry.second << '\n';
    }
    return 0;
}
```

Predict before you run: which fruit comes out first?

`entry.first` is the key and `entry.second` the value. `auto` asks the compiler to write the type for you; here the full type is long and adds nothing.

## Counting with a map

If you use `[]` with a key that doesn't exist, the map creates it with the value 0 (or an empty text). That makes counting very easy: `counts[word]++` works the first time and every time after.

```cpp run
#include <iostream>
#include <map>
#include <string>
#include <vector>

int main() {
    std::vector<std::string> votes = {"red", "blue", "red", "green", "red", "blue"};
    std::map<std::string, int> counts;
    for (const std::string& vote : votes) {
        counts[vote]++;
    }
    for (const auto& entry : counts) {
        std::cout << entry.first << " " << entry.second << '\n';
    }
    return 0;
}
```

Predict before you run: how many votes does `red` have? In what order do the colors come out?

## Is the key there? count and find

Since `[]` creates keys, it is no good for asking whether something is there: it would add it. Use `count(key)` instead, which returns 1 if the key is there and 0 if not, without creating anything.

```cpp run
#include <iostream>
#include <map>
#include <string>
#include <vector>

int main() {
    std::map<std::string, std::string> phones;
    phones["ana"] = "555-1234";
    std::vector<std::string> names = {"ana", "zoe"};
    for (const std::string& name : names) {
        if (phones.count(name) == 1) {
            std::cout << name << " " << phones[name] << '\n';
        } else {
            std::cout << name << " unknown" << '\n';
        }
    }
    std::cout << phones.size() << '\n';
    return 0;
}
```

Predict before you run: how many pairs does the map have at the end?

There is also `find(key)`, which returns a position inside the map; if it equals `phones.end()`, the key isn't there. It does the same as `count` with more typing, so in this route you will use `count`.

## Common errors

Forgetting `#include <map>`:

```text
main.cpp:5:10: error: 'map' is not a member of 'std'
main.cpp:2:1: note: 'std::map' is defined in header '<map>'; this is probably fixable by adding '#include <map>'
```

Same as with `<vector>`: add the `#include` the note points to.

Asking `at` for a key that doesn't exist:

```text
terminate called after throwing an instance of 'std::out_of_range'
  what():  map::at
```

`at` doesn't create the key, it stops. Check first with `count`.

Using a key of the wrong type, like `ages[20]` on a map with text keys. The message is very long; look only at the first line:

```text
main.cpp:7:9: error: no match for 'operator[]' (operand types are 'std::map<std::__cxx11::basic_string<char>, int>' and 'int')
```

It says there is no `[]` that takes an `int` on that map. `basic_string<char>` is the internal name of `std::string`.

Reading with `[]` just to look: there is no error, but it creates empty pairs that later show up when you loop over the map.

## New words

- **Map**: a collection of key and value pairs. Example: `std::map<std::string, int> ages;`.
- **Key**: what you use to look things up. Each key appears once. Example: `"ana"`.
- **Value**: what you store next to the key. Example: `20`.
- **`first` and `second`**: the key and the value of a pair when looping over the map.
- **`auto`**: lets the compiler write a variable's type.
- **`count`**: returns 1 if the key is there and 0 if not.
