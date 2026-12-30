<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Hash tables

## Why it matters

To find a card by its code, you could scan the whole file. A hash table points you to a small group of candidates so you can check which one has the exact code.

## Turn a key into a bucket number

Picture a list of buckets numbered from zero. A **hash function** turns a key into a number. Our model adds the `ord` value of each character and takes the remainder after dividing by the number of buckets. The remainder is always a valid index if there is at least one bucket. With the same key and bucket count, you get the same index. This simple rule makes it possible to work out examples by hand.

```python run
def bucket_index(key, size):
    return sum(ord(letter) for letter in key) % size


for key in ["AB", "BA", "C"]:
    print(key, bucket_index(key, 4))
```

Predict before you run. Which bucket do `AB` and `BA` share? With four buckets, which indices can the remainder produce?

## Keep several keys in one bucket

Two different keys can give the same index. That is a **collision**. In this model, each bucket has a list of key-value pairs. To insert, look for the exact key in its list. If it is present, update the pair in place. If it is new, put it at the end of the bucket. To look up a key, select the bucket and scan its pairs until you find the key. Keys in each bucket stay in arrival order.

```python run
def bucket_index(key, size):
    return sum(ord(letter) for letter in key) % size


def store(buckets, key, value):
    bucket = buckets[bucket_index(key, len(buckets))]
    for index, (saved_key, _) in enumerate(bucket):
        if saved_key == key:
            bucket[index] = (key, value)
            return
    bucket.append((key, value))


def lookup(buckets, key):
    for saved_key, value in buckets[bucket_index(key, len(buckets))]:
        if saved_key == key:
            return value
    return None


buckets = [[] for _ in range(4)]
store(buckets, "BA", 3)
store(buckets, "AB", 7)
store(buckets, "BA", 9)
print(buckets[3])
print(lookup(buckets, "G"))
```

Predict before you run. In what order do the two keys appear in the bucket? What does a lookup return for an absent code that lands in that bucket?

## Notice how full the buckets are

The **load factor** is the number of distinct keys divided by the number of buckets. It measures how many keys are in each bucket on average, though any one bucket may have many more. With a function that spreads keys well, keeping that factor low makes average lookups shorter. If you create more buckets, calculate the index again for each key: with a different divisor, a key may land in a different position. Our example function includes every letter in the sum but loses their order.

```python run
keys = ["AB", "BA", "C", "E"]
for size in [2, 4]:
    buckets = [[] for _ in range(size)]
    for key in keys:
        index = sum(ord(letter) for letter in key) % size
        buckets[index].append(key)
    print(len(keys) / size, buckets)
```

Predict before you run. How does the factor change when you go from 2 to 4 buckets? Which pair of keys still lands together?

The table counts the work for keys with bounded length. For longer strings, include the cost of reading their characters when calculating the index and checking equality. Insertion costs assume the bucket count stays the same during that operation.

| Operation with n keys | Average with good distribution and bounded load | Worst case |
| --- | --- | --- |
| Look up a key | O(1) | O(n) |
| Insert or update a key | O(1) amortized | O(n) |

In Python, use `dict` to associate keys with values and `set` to test membership. Both use hashes and manage storage and collisions internally. A key must be **hashable**: its Python hash must stay stable, and equal keys must share a hash. Use immutable keys such as integers or strings. A tuple works if all of its elements are hashable.

## Common mistakes

- Treating a bucket match as a key match. Compare the whole key before returning a value.
- Creating buckets with `[[]] * size`. Every position points to the same list.
- Using a list as a Python dictionary key. The interpreter raises `TypeError: unhashable type: 'list'`.

## Try it

- Find three different keys that land in one bucket. Look for a fourth absent key in that same bucket.
- Distribute the same keys with two and with five buckets. Compare the load factor and the size of the fullest bucket.
