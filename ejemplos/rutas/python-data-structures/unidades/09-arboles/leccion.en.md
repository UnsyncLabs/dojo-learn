<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Binary search trees

## Why it matters

If part codes arrive out of order and you want to look them up as you go, a search tree puts each code on a branch according to its value. It also lets you read all the codes in order by working through the branches from left to right.

## Insert from the root

The **root** is the first node you check. Each node holds a value and up to two children. Every value in the left branch is smaller than the node's value, and every value in the right branch is larger. This rule holds at every level. Here we ignore duplicates. Use `None` for a missing child or an empty tree.

```text
    8
   / \
  3   10
   \
    6
```

To insert, compare with the current node and follow just one side. When you reach `None`, return the new node. The call that sent you down that side stores the returned reference. Save the result when inserting the first value too, this time as the root.

```python run
class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def insert(node, value):
    if node is None:
        return Node(value)
    if value < node.value:
        node.left = insert(node.left, value)
    elif value > node.value:
        node.right = insert(node.right, value)
    return node


root = None
for value in [8, 3, 10, 6, 3]:
    root = insert(root, value)
print(root.left.value, root.left.right.value)
```

Predict before you run. Which comparisons lead 6 to its place? Which references change when you insert the second 3?

## Search one branch and traverse both

To find 6 in the diagram, start at 8. Since 6 is smaller, go to 3. Since it is greater than 3, go right and find it. Each comparison rules out a whole branch. If you reach a missing child, the value is absent.

To read every value in ascending order, visit the left subtree first, then the node, and finally the right subtree. Recursion lets you apply the same sequence to each child. A missing node is the base case.

```python run
class Node:
    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right


def search(node, target):
    while node is not None and target != node.value:
        if target < node.value:
            node = node.left
        else:
            node = node.right
    return node is not None


def show_in_order(node):
    if node is not None:
        show_in_order(node.left)
        print(node.value)
        show_in_order(node.right)


root = Node(8, Node(3, right=Node(6)), Node(10))
show_in_order(root)
print(search(root, 7))
```

Predict before you run. Which node prints just before 8? Which node is the last one you check when looking for 7?

## Measure the height

Height is the number of edges on the longest path from the root to a leaf, a node with no children. A leaf has height 0, and we assign height -1 to the empty tree. Inserting already sorted data can produce a single chain down the right. A search can then visit every node.

```python run
class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def insert(node, value):
    if node is None:
        return Node(value)
    if value < node.value:
        node.left = insert(node.left, value)
    elif value > node.value:
        node.right = insert(node.right, value)
    return node


def height(node):
    if node is None:
        return -1
    return 1 + max(height(node.left), height(node.right))


for values in [[3, 6, 8, 10], [8, 3, 10, 6]]:
    root = None
    for value in values:
        root = insert(root, value)
    print(height(root))
```

Predict before you run. How many edges are on the longest path in each tree? Which tree puts 10 closer to the root?

| Operation with n nodes | Average with random insertion order | Worst case |
| --- | --- | --- |
| Search or insert | O(log n) | O(n) |
| Traverse in order or measure height | O(n) | O(n) |

For membership checks in Python, a `set` is often enough. If you have a sorted list with frequent lookups and few insertions, you can use `bisect`, which you saw in unit 6. Balanced trees rearrange branches to keep their height low. Here we practice insertion and search.

## Common mistakes

- Storing larger values on the left while searching for them on the right.
- Ignoring the reference returned by insertion and losing the newly created child.
- Counting nodes when height is defined in edges.

## Try it

- Draw which references change when you insert 4 and then 5 into the tree in the diagram.
- Insert the same five numbers in two orders and identify which search gets the most extra steps.
