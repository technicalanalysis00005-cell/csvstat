"""CLI interface for csvstat."""

import argparse
import json
import sys
import os

from csvstat.core import analyze_csv


def format_value(v):
    """Format a value for display."""
    if isinstance(v, float):
        return f"{v:,.2f}"
    if isinstance(v, int):
        return f"{v:,}"
    return str(v)


def print_text_report(filepath: str, stats: list[dict], show_types: bool, summary_only: bool):
    """Print human-readable stats."""
    total_rows = stats[0]["total"] if stats else 0
    header = f"=== {os.path.basename(filepath)}: {total_rows:,} rows, {len(stats)} columns ==="
    print(header)
    print()

    if summary_only or show_types:
        for s in stats:
            null_pct = (s["nulls"] / total_rows * 100) if total_rows else 0
            if show_types:
                print(f"  {s['name']:30s} {s['type']:10s} nulls={s['nulls']} ({null_pct:.1f}%)")
            else:
                print(f"  {s['name']:30s} type={s['type']}  nulls={s['nulls']}  unique={s['unique']}")
        if summary_only:
            file_size = os.path.getsize(filepath)
            size_str = f"{file_size / 1024:.1f} KB" if file_size < 1024 * 1024 else f"{file_size / (1024*1024):.1f} MB"
            print(f"\n  File size: {size_str}")
        return

    for s in stats:
        print(f"Column: {s['name']}")
        parts = [f"Type: {s['type']}", f"Nulls: {s['nulls']}", f"Unique: {s['unique']}"]
        print(f"  {' | '.join(parts)}")

        if s["type"] == "integer":
            line = f"  Min: {format_value(s.get('min', 'N/A'))} | Max: {format_value(s.get('max', 'N/A'))} | Mean: {format_value(s.get('mean', 'N/A'))}"
            if "median" in s:
                line += f" | Median: {format_value(s['median'])}"
            if "std" in s:
                line += f" | Std: {format_value(s['std'])}"
            print(line)

        elif s["type"] == "float":
            line = f"  Min: {format_value(s.get('min', 'N/A'))} | Max: {format_value(s.get('max', 'N/A'))} | Mean: {format_value(s.get('mean', 'N/A'))}"
            if "std" in s:
                line += f" | Std: {format_value(s['std'])}"
            print(line)

        elif s["type"] == "date":
            if "earliest" in s:
                print(f"  Earliest: {s['earliest']} | Latest: {s['latest']}")

        elif s["type"] == "boolean":
            print(f"  True: {s.get('true_count', 0)} | False: {s.get('false_count', 0)}")

        else:  # string
            if "min_length" in s:
                print(f"  Min length: {s['min_length']} | Max length: {s['max_length']} | Avg length: {s['avg_length']}")
            if "top_values" in s:
                tops = ", ".join(f"{v}({c})" for v, c in s["top_values"])
                print(f"  Top values: {tops}")

        print()


def main():
    parser = argparse.ArgumentParser(
        prog="csvstat",
        description="Fast CLI tool for instant CSV file statistics."
    )
    parser.add_argument("file", help="CSV file to analyze")
    parser.add_argument("--columns", "-c", help="Comma-separated column names to analyze")
    parser.add_argument("--json", "-j", action="store_true", dest="json_output", help="Output as JSON")
    parser.add_argument("--types", "-t", action="store_true", help="Show column types only")
    parser.add_argument("--summary", "-s", action="store_true", help="Quick summary (row count, columns)")

    args = parser.parse_args()

    if not os.path.isfile(args.file):
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        sys.exit(1)

    columns = [c.strip() for c in args.columns.split(",")] if args.columns else None

    try:
        stats = analyze_csv(args.file, columns)
    except Exception as e:
        print(f"Error analyzing CSV: {e}", file=sys.stderr)
        sys.exit(1)

    if not stats:
        print("No data found in CSV file.", file=sys.stderr)
        sys.exit(1)

    if args.json_output:
        print(json.dumps(stats, indent=2, default=str))
    else:
        print_text_report(args.file, stats, args.types, args.summary)


if __name__ == "__main__":
    main()
