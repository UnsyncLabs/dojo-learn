<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Recursion

## Why it matters

To count the cards in a linked chain, you can count the first card and hand off the rest to another call. Recursion lets you express that idea as a function that calls itself to solve a smaller problem.

## Find where to stop

The **base case** has a direct answer. When counting nodes, an empty chain has zero. The **recursive case** counts the current node and asks for the length of the chain starting at the next node. Each call follows one link toward the end. Before writing that call, work out what gets smaller as you approach the base case. Here it is the number of remaining nodes.

```python run
class Node:
    def __init__(self, value, following=None):
        self.value = value
        self.next = following


def count_nodes(node):
    if node is None:
        return 0
    return 1 + count_nodes(node.next)


head = Node(3, Node(5, Node(7)))
print(count_nodes(head))
print(count_nodes(None))
```

Predict before you run. How many calls does the three-node chain take, including the call that receives `None`? What does each line print?

## Follow the call stack

Recall the stack from unit 2: the last item added is the first one removed. Python keeps a **call stack** with the arguments, local variables, and the point where each call will resume. In this example, a call waits for the next one to finish before printing its second line.

```text
Calls go in first         Then they come out
top  -> visit(0)           visit(0) finishes first
        visit(1)           visit(1) takes over
base -> visit(2)           visit(2) finishes last
```

```python run
def visit(level):
    print("IN", level)
    if level > 0:
        visit(level - 1)
    print("OUT", level)


visit(2)
```

Predict before you run. In what order do the numbers appear on the `OUT` lines? Which line appears right before the first `OUT`?

## Save results you will need again

The Fibonacci sequence starts with 0 and 1. Each later value is the sum of the previous two. Calculating both from scratch repeats work: when you ask for value 5, both the branch for 4 and the branch for 3 need value 2. **Memoization** stores each result under its argument in a dictionary. A later call with the same argument can return the stored value.

```python run
def fibonacci(index, memo):
    if index not in memo:
        memo[index] = fibonacci(index - 1, memo) + fibonacci(index - 2, memo)
    return memo[index]


memo = {0: 0, 1: 1}
print(fibonacci(5, memo))
print(sorted(memo))
print(fibonacci(4, memo))
```

Predict before you run. Which keys are in the dictionary after calculating value 5? If you ask for value 4 next, does it need to open another branch?

To walk a long chain, a `while` loop uses constant extra space. The recursive version keeps a call for each node. Python limits stack depth and can raise `RecursionError` even when the base case is correct. To add successive Fibonacci terms in order, a loop that keeps the last two values is enough as well.

| Operation | Time | Extra space |
| --- | --- | --- |
| Count n nodes recursively | O(n) | O(n) |
| Count n nodes with a loop | O(n) | O(1) |
| Compute term n with memoization | O(n) | O(n) |

For Fibonacci, count additions and average dictionary access costs, leaving out the growing size of the integers.

## Common mistakes

- Calling the function with the same argument so it never reaches the base case. Python may raise `RecursionError: maximum recursion depth exceeded`.
- Calling the function without returning its result when the previous call needs that value.
- Creating a fresh dictionary in every call. The branches can no longer share results.

## Try it

- Write a function that sums the values in a short linked chain and draw its stack.
- Print when a Fibonacci term is calculated and when it is retrieved. Try term 6.
