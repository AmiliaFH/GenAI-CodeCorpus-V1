#!/usr/bin/env python3
"""
csv_stats.py

Reads 'data.csv', automatically detects numeric columns, and prints
mean, median, and standard deviation for each one.

Usage:
    python3 csv_stats.py [path/to/data.csv]

If no path is given, it defaults to 'data.csv' in the current directory.
Uses only the Python standard library (csv, statistics, sys).
"""

import csv
import statistics
import sys
from typing import Dict, List, Optional

DEFAULT_FILENAME = "data.csv"
NUMERIC_RATIO_THRESHOLD = 0.5  # a column counts as "numeric" if at least
                                # half of its non-missing values parse as numbers


def is_number(value: Optional[str]) -> bool:
    """Return True if value can be parsed as a float."""
    if value is None:
        return False
    try:
        float(value.strip())
        return True
    except (ValueError, AttributeError):
        return False


def load_rows(filepath: str) -> List[Dict[str, str]]:
    """Read the CSV into a list of dicts, raising a clear error on failure."""
    try:
        with open(filepath, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                print(f"Error: '{filepath}' is empty (no header row found).")
                sys.exit(1)
            return list(reader)
    except FileNotFoundError:
        print(f"Error: file '{filepath}' was not found.")
        sys.exit(1)
    except csv.Error as e:
        print(f"Error: could not parse '{filepath}' as CSV ({e}).")
        sys.exit(1)
    except UnicodeDecodeError as e:
        print(f"Error: could not decode '{filepath}' as UTF-8 ({e}).")
        sys.exit(1)


def analyze_column(rows: List[Dict[str, str]], column: str) -> Optional[dict]:
    """
    Inspect one column. Returns a stats dict if the column is numeric,
    or None if it should be treated as non-numeric / skipped.
    """
    total = len(rows)
    numeric_values: List[float] = []
    missing = 0
    invalid = 0

    for row in rows:
        raw = row.get(column)
        if raw is None or raw.strip() == "":
            missing += 1
            continue
        if is_number(raw):
            numeric_values.append(float(raw))
        else:
            invalid += 1

    non_missing = total - missing
    if non_missing == 0 or not numeric_values:
        return None  # nothing usable in this column

    numeric_ratio = len(numeric_values) / non_missing
    if numeric_ratio < NUMERIC_RATIO_THRESHOLD:
        return None  # mostly text -> not treated as a numeric column

    stats = {
        "count_total": total,
        "count_numeric": len(numeric_values),
        "missing": missing,
        "invalid": invalid,
        "mean": statistics.mean(numeric_values),
        "median": statistics.median(numeric_values),
        "stdev": statistics.stdev(numeric_values) if len(numeric_values) >= 2 else None,
    }
    return stats


def print_report(results: Dict[str, Optional[dict]]) -> None:
    numeric_cols = {c: s for c, s in results.items() if s is not None}

    if not numeric_cols:
        print("No numeric columns were detected in the file.")
        return

    print("=" * 72)
    print("DESCRIPTIVE STATISTICS")
    print("=" * 72)

    for col, s in numeric_cols.items():
        stdev_display = f"{s['stdev']:.4f}" if s["stdev"] is not None else "N/A (needs >=2 values)"
        print(f"\nColumn: {col}")
        print(f"  Rows total       : {s['count_total']}")
        print(f"  Numeric values   : {s['count_numeric']}")
        print(f"  Missing values   : {s['missing']}")
        print(f"  Invalid (non-numeric) values ignored : {s['invalid']}")
        print(f"  Mean             : {s['mean']:.4f}")
        print(f"  Median           : {s['median']:.4f}")
        print(f"  Std. deviation   : {stdev_display}")

    skipped = [c for c, s in results.items() if s is None]
    if skipped:
        print("\n" + "-" * 72)
        print("Columns skipped (not enough numeric data):")
        for col in skipped:
            print(f"  - {col}")

    print("=" * 72)


def main() -> None:
    filepath = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FILENAME
    rows = load_rows(filepath)

    if not rows:
        print(f"'{filepath}' contains a header but no data rows.")
        return

    fieldnames = rows[0].keys()
    results = {col: analyze_column(rows, col) for col in fieldnames}
    print_report(results)


if __name__ == "__main__":
    main()
