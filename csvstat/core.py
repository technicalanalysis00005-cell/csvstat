"""Core CSV analysis engine."""

import csv
import io
import math
import os
import statistics
from collections import Counter
from datetime import datetime, date
from typing import Any


DATE_FORMATS = [
    "%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d",
    "%Y-%m-%d %H:%M:%S", "%m/%d/%Y %H:%M:%S",
    "%d-%b-%Y", "%b %d, %Y",
]


def detect_encoding(filepath: str) -> str:
    """Try UTF-8, fall back to Latin-1."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            f.read(8192)
        return "utf-8"
    except UnicodeDecodeError:
        return "latin-1"


def detect_type(values: list[str]) -> str:
    """Detect column type from non-empty values."""
    if not values:
        return "string"

    # Boolean check
    bool_vals = {"true", "false", "yes", "no", "1", "0", "t", "f", "y", "n"}
    if all(v.lower() in bool_vals for v in values):
        return "boolean"

    # Integer check
    int_count = 0
    for v in values:
        try:
            int(v)
            int_count += 1
        except ValueError:
            pass
    if int_count / len(values) > 0.9:
        return "integer"

    # Float check
    float_count = 0
    for v in values:
        try:
            float(v)
            float_count += 1
        except ValueError:
            pass
    if float_count / len(values) > 0.9:
        return "float"

    # Date check
    for fmt in DATE_FORMATS:
        date_count = 0
        for v in values:
            try:
                datetime.strptime(v, fmt)
                date_count += 1
            except ValueError:
                pass
        if date_count / len(values) > 0.8:
            return "date"

    return "string"


def compute_stats(col_name: str, values: list[str], col_type: str) -> dict:
    """Compute statistics for a single column."""
    non_empty = [v for v in values if v.strip()]
    nulls = len(values) - len(non_empty)
    unique = len(set(non_empty))

    result: dict[str, Any] = {
        "name": col_name,
        "type": col_type,
        "nulls": nulls,
        "unique": unique,
        "total": len(values),
    }

    if not non_empty:
        return result

    if col_type == "integer":
        nums = [int(v) for v in non_empty]
        result["min"] = min(nums)
        result["max"] = max(nums)
        result["mean"] = round(statistics.mean(nums), 2)
        if len(nums) > 1:
            result["std"] = round(statistics.stdev(nums), 2)
        try:
            result["median"] = statistics.median(nums)
        except statistics.StatisticsError:
            pass

    elif col_type == "float":
        nums = [float(v) for v in non_empty]
        result["min"] = min(nums)
        result["max"] = max(nums)
        result["mean"] = round(statistics.mean(nums), 2)
        if len(nums) > 1:
            result["std"] = round(statistics.stdev(nums), 2)
        try:
            result["median"] = statistics.median(nums)
        except statistics.StatisticsError:
            pass

    elif col_type == "date":
        parsed = []
        for fmt in DATE_FORMATS:
            try:
                parsed = [datetime.strptime(v, fmt) for v in non_empty]
                break
            except ValueError:
                continue
        if parsed:
            result["earliest"] = min(parsed).strftime("%Y-%m-%d")
            result["latest"] = max(parsed).strftime("%Y-%m-%d")

    elif col_type == "boolean":
        counter = Counter(v.lower() for v in non_empty)
        result["true_count"] = sum(c for k, c in counter.items() if k in {"true", "yes", "1", "t", "y"})
        result["false_count"] = len(non_empty) - result["true_count"]

    else:  # string
        lengths = [len(v) for v in non_empty]
        result["min_length"] = min(lengths)
        result["max_length"] = max(lengths)
        result["avg_length"] = round(statistics.mean(lengths), 1)
        # Top values (only if few unique)
        if unique <= 20:
            counter = Counter(non_empty)
            result["top_values"] = counter.most_common(5)

    return result


def analyze_csv(filepath: str, columns: list[str] | None = None) -> list[dict]:
    """Analyze a CSV file and return stats for each column."""
    encoding = detect_encoding(filepath)
    file_size = os.path.getsize(filepath)

    with open(filepath, "r", encoding=encoding, newline="") as f:
        # Sniff dialect
        sample = f.read(8192)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample)
        except csv.Error:
            dialect = csv.excel

        reader = csv.DictReader(f, dialect=dialect)
        if not reader.fieldnames:
            return []

        fieldnames = list(reader.fieldnames)
        if columns:
            fieldnames = [c for c in fieldnames if c in columns]

        # Collect values per column
        col_values: dict[str, list[str]] = {col: [] for col in fieldnames}
        row_count = 0

        for row in reader:
            row_count += 1
            for col in fieldnames:
                col_values[col].append(row.get(col, ""))

    # Detect types and compute stats
    results = []
    for col in fieldnames:
        col_type = detect_type(col_values[col])
        stats = compute_stats(col, col_values[col], col_type)
        results.append(stats)

    return results
