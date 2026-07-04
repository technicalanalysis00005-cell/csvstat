# csvstat

Fast CLI tool for instant CSV file statistics. Zero dependencies — pure Python stdlib.

## Install

```bash
pip install csvstat
```

Or run directly:
```bash
python -m csvstat data.csv
```

## Usage

```bash
# Basic stats
csvstat data.csv

# Stats for specific columns
csvstat data.csv --columns name,age,salary

# JSON output
csvstat data.csv --json

# Only show column types
csvstat data.csv --types

# Quick summary (row count, columns, memory)
csvstat data.csv --summary
```

## Output Example

```
=== data.csv: 1000 rows, 5 columns ===

Column: name
  Type: string | Nulls: 0 | Unique: 987
  Min length: 3 | Max length: 24 | Avg length: 11.2

Column: age
  Type: integer | Nulls: 12 | Unique: 65
  Min: 18 | Max: 89 | Mean: 42.3 | Median: 41

Column: salary
  Type: float | Nulls: 3 | Unique: 891
  Min: 28000.00 | Max: 195000.00 | Mean: 67234.50 | Std: 23451.22

Column: department
  Type: string | Nulls: 0 | Unique: 8
  Top values: Engineering(312), Sales(198), Marketing(145)

Column: start_date
  Type: date | Nulls: 0 | Unique: 743
  Earliest: 2015-03-12 | Latest: 2024-11-28
```

## Features

- Zero dependencies — pure Python 3.8+ stdlib
- Automatic type detection (int, float, date, string, boolean)
- Null counting per column
- Numeric stats: min, max, mean, median, std deviation
- String stats: min/max/avg length, unique count
- Top values for categorical columns
- JSON output for scripting/piping
- Handles large files with streaming (low memory)
- Supports UTF-8, Latin-1, and auto-detected encodings

## As Library

```python
from csvstat.core import analyze_csv

stats = analyze_csv("data.csv")
for col in stats:
    print(f"{col['name']}: {col['type']} | nulls={col['nulls']} | unique={col['unique']}")
```

## License

MIT
