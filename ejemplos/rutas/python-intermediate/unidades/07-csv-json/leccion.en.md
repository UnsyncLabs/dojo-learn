<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# CSV and JSON

## Why it matters

Data comes in many shapes. A stock count may arrive as CSV rows, while a record with options and lists fits naturally in JSON. The standard library can turn both formats into Python values and produce output that is easy to read or compare.

## Respect CSV quoting

CSV uses commas to separate fields. When a field contains a comma as part of its text, it can be enclosed in double quotes. Splitting the line with `split(",")` mistakes that comma for a column break. Give `csv.reader` a collection of complete lines, such as strings you collected with `input()`. The reader goes through the rows and yields a list of strings for each one. A quantity like `"4"` is still text until you convert it.

```python run
import csv

lines = ['"A, B",4', 'C,0', '"D",2']
for label, quantity in csv.reader(lines):
    print(f"[{label}] {int(quantity) * 2}")
```

Predict before you run: What text ends up inside the first pair of brackets? How many fields does that row have?

## Read by column name

With a header row, `csv.DictReader` uses the first row as field names and yields one dictionary per data row. Looking up a field by name lets you rearrange the columns in the file without changing the calculation. The values are still strings. With just a header, the reader yields no data rows and a sum of quantities starts and ends at zero.

```python run
import csv

lines = ["shelf,qty", "B,3", "A,2"]
rows = csv.DictReader(lines)
print(sum(int(row["qty"]) for row in rows))
```

Predict before you run: What total do you get? What happens to the total if you swap the two columns in every row, including the header?

## Turn JSON text into values and back

`json.loads` takes a JSON string and returns Python values. A JSON object becomes a dictionary and an array becomes a list. The booleans `true` and `false` become `True` and `False`. After working with those values, use `json.dumps` to get a JSON string. `sort_keys=True` orders object keys when writing. `indent=2` indents by two spaces per level and makes nested structures easier to read.

```python run
import json

record = json.loads('{"ready": false, "levels": [3, 1]}')
record["ready"] = True
print(json.dumps(record, sort_keys=True, indent=2))
```

Predict before you run: Which key comes first? Does the order of the list items change? How is the boolean written in the output?

## Common mistakes

- An empty CSV field still occupies a column. Removing it before looking up by position shifts the fields that follow it.
- If the header says `qty` and you ask for `row["Qty"]`, you get `KeyError: 'Qty'`. Use the exact header name.
- JSON text requires double quotes around keys. Passing `"{'qty': 2}"` to `json.loads` raises `JSONDecodeError: Expecting property name enclosed in double quotes`.

## Try it

- Prepare three CSV rows with a header and a quoted text field containing a comma. Read and print only that field.
- Read a JSON object containing a list of quantities, add one to the end, and output the object with sorted keys and indentation.
