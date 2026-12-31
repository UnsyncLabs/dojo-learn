<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Linked lists

## Why it matters

Sometimes you already know where to insert or remove an item and only need to change what points to it. A linked list lets you study that operation and see how objects form a structure by keeping references to one another.

## Connect objects and follow their links

Each **node** holds a value and a `next` attribute. For the first time in this course, an object directly holds a reference to another object of the same class. If you write `first.next = second`, the attribute and the name `second` both lead to the same node. A separate reference, `head`, points to the first node. The final node has `None` as its `next` value. In an empty list, `head` is also `None`.

```text
1. head -> [3] -> None       [7] -> None
2. head -> [3] -> [7] -> None
```

At first you have two separate objects. After assigning `first.next`, you can reach both from `head`. To traverse the list, advance a separate reference from node to node until it reaches `None`.

```python run
class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


first = Node(3)
second = Node(7)
head = first
first.next = second
current = head
while current is not None:
    print(current.value)
    current = current.next
```

Predict before you run. What order prints? What remains reachable from `head` if you assign `None` to `first.next`?

## Change links in the right order

To insert after a known node, first keep a path to the part that follows it. In the diagram, the node with value 5 links to 7 before you redirect the link from 3. If you update the link from 3 first, its `next` already leads to 5 and you may lose the only reference to the rest of the chain.

```text
1. head -> [3] -> [7] -> None
2. new  -> [5] -> [7] -> None
3. head -> [3] -> [5] -> [7] -> None
```

To remove a node in the middle, have the preceding node point directly to the removed node's successor. To insert at the head, link the new node to the old head before moving `head`. To remove from the head, move `head` to the next node if a first node exists.

```python run
class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


head = Node(3)
head.next = Node(7)
new = Node(5)
new.next = head.next
head.next = new
print(head.next.value)

head.next = head.next.next
print(head.next.value)
```

Predict before you run. Which link do you read to skip 5? What value does the program print after the removal?

## Reverse a chain without losing the rest

When reversing the chain, keep a reference to the next node before changing the current link. Point the current node toward the already reversed part and move forward using the saved reference. The first node you visit ends up with `None` as its `next` value. At the end, the last node you visited becomes the new head.

```python run
class Node:
    def __init__(self, value, following=None):
        self.value = value
        self.next = following


head = Node(3, Node(5, Node(7)))
previous = None
current = head
while current is not None:
    following = current.next
    current.next = previous
    previous = current
    current = following
head = previous

current = head
while current is not None:
    print(current.value)
    current = current.next
```

Predict before you run. Which values print during traversal? Just after reversing the first link, which variable lets you reach the original second node?

| Operation | Singly linked list | Python list |
| --- | --- | --- |
| Look up by index | O(n) in the worst case | O(1) |
| Insert or remove at the head | O(1) | O(n) |
| Insert or remove after a known predecessor | O(1) | O(n) in the worst case |
| Reverse | O(n) | O(n) |

If you have to find the predecessor, that search can take O(n). In Python, `list` is usually a good fit for indexed access and `deque` for operations at both ends. Explicit nodes are useful when you want to control the links.

## Common mistakes

- Reading `current.next` when `current` is already `None`. Python raises `AttributeError: 'NoneType' object has no attribute 'next'`.
- Accidentally pointing a node at itself. A traversal that expects to reach `None` keeps looping.
- Moving `head` during traversal when you still need to keep the start of the list. Use a separate reference to advance.

## Try it

- Draw and run an insertion at the head of an empty chain and then one at the head of a two-node chain.
- Reverse a chain twice and check the order of the values after each reversal.
