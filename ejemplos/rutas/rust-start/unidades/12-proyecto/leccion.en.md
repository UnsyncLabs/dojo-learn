<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Text summary project

Build a report that shows how many lines and words a text contains and which words occur most often. Test each piece on its own so you can locate a problem before assembling the report.

## Separate the header from the text

**Header**. The first line with an instruction for the report. `2` asks for up to two distinct words.

The report starts with a choice: how many words to show. Read that N with `next()` before the loop and convert it to `usize`, the type for lengths and indices. This project guarantees a header and allows empty text. Count the lines remaining after the header. A blank line still counts. At the workbench enter `2` and then `mint`, each on its own line. Try an input with just the header as well.

```rust run
fn main() {
    let mut lines = std::io::stdin().lines();
    let limit: usize = lines.next().unwrap().unwrap().trim().parse().unwrap();
    let mut count = 0;
    for line in lines {
        let _text = line.unwrap();
        count += 1;
    }
    println!("{} {}", limit, count);
}
```

Predict before you run: Which number is the limit and which is the line count? What happens if you enter just 2?

Check the example output.

```text
2 1
```

## Count words on each line

**Occurrence**. Each appearance of a word. `mint mint` contains two occurrences of `mint`.

Here a word is a span between whitespace. `split_whitespace()` separates words across multiple spaces or tabs and produces no empty words. Count lines in the outer loop and words in the inner loop. To check just the word count of one line first, call `count()` on its iterator. In free text, capitalization and punctuation stay part of each word. The ranking challenges use lowercase ASCII words to pin down alphabetical order.

```rust run
fn main() {
    let lines = ["mint  basil", "", "basil\tsage"];
    for line in lines {
        println!("{}", line.split_whitespace().count());
    }
}
```

Predict before you run: What does the blank line contribute? How many words are there in all?

Check the example output.

```text
2
0
2
```

## Keep the frequencies

**Frequency**. The number of occurrences of a word. In `mint moss mint`, the frequency of `mint` is 2.

Add per-word counts to the same loop that counts occurrences. Each `&str` from `split_whitespace()` is borrowed from the current line. To keep the key in the map after that iteration ends, make a `String` with `to_string()`. Increment that word's entry every time it appears. When testing this piece, check that a word on two separate lines increments the same counter.

```rust run
use std::collections::HashMap;

fn main() {
    let mut counts = HashMap::new();
    for text in ["mint sage", "mint"] {
        let line = String::from(text);
        for word in line.split_whitespace() {
            *counts.entry(word.to_string()).or_insert(0) += 1;
        }
    }
    println!("{}", counts.get("mint").unwrap_or(&0));
}
```

Predict before you run: How often is the mint entry updated? How many keys remain at the end?

Check the example output.

```text
2
```

## Rank and limit the report

**Tie-break**. A rule that decides order when two counts match. Here the word that comes first alphabetically wins.

Move the pairs into a vector and use `sort_by`, which asks a closure to order two rows. `cmp` reports the ordering of its two values. Comparing the second count to the first puts the largest counts first. Use `then_with` to compare words only when counts tie. Apply `take(N)` after sorting to keep the first available rows. When you assemble the report, print the totals before the ranking.

```rust run
fn main() {
    let mut rows = vec![("sage", 2), ("mint", 3), ("basil", 2)];
    rows.sort_by(|(word_a, count_a), (word_b, count_b)| {
        count_b.cmp(count_a).then_with(|| word_a.cmp(word_b))
    });
    for (word, count) in rows.into_iter().take(2) {
        println!("{} {}", word, count);
    }
}
```

Predict before you run: Which word wins the tie for second place? What prints if the limit drops to zero?

Check the example output.

```text
mint 3
basil 2
```

## Common errors

If the header is `two`, converting it to `usize` returns `Err`. Calling `unwrap()` on that error stops the program. The challenge supplies a valid integer header. For manual practice, enter a number such as `2`. The message looks like this.

```text
called `Result::unwrap()` on an `Err` value: ParseIntError { kind: InvalidDigit }
```

- Counting the header as text adds a line and may add a word that was never in the message. Read it before the loop.
- Sorting only by frequency leaves tied rows in map iteration order. Compare words when counts tie.
- Applying the limit before sorting discards candidates based on map order. Trim the vector after ranking.

## Try it

- Try empty text, one blank line, and text with a repeated word.
- Change the limit so two words tie for the last printed slot.

## New words

- **Header**. The first line with an instruction for the report.
- **Occurrence**. Each appearance of a word.
- **Frequency**. The number of occurrences of a word.
- **Tie-break**. A rule that decides order when two counts match.
