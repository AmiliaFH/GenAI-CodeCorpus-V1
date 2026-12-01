#!/usr/bin/env python3
"""
Descriptive statistics for 'data.csv'.

Reads a CSV file named 'data.csv' from the current working directory,
automatically detects which columns are numeric, and prints the count,
mean, median, and standard deviation for each of those columns.

Requirements:
    - Python 3.11
    - Standard library only (csv, statistics, sys, pathlib)

Usage:
    python3 stats.py
"""

from __future__ import annotations

import csv
import statistics
import sys
from pathlib import Path

CSV_FILENAME = "data.csv"


def is_number(value: str | None) -> bool:
    """Return True if the given string can be parsed as a float."""
    if value is None:
        return False
    value = value.strip()
    if value == "":
        return False
    try:
        float(value)
        return True
    except ValueError:
        return False


def load_csv(filepath: str) -> tuple[list[str], list[dict[str, str]]]:
    """Read a CSV file and return (fieldnames, rows-as-dicts)."""
    path = Path(filepath)
    if not path.exists():
        print(f"Error: file '{filepath}' was not found.", file=sys.stderr)
        sys.exit(1)

    try:
        with path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                print("Error: CSV file has no header row / is empty.", file=sys.stderr)
                sys.exit(1)
            rows = list(reader)
            return list(reader.fieldnames), rows
    except csv.Error as exc:
        print(f"Error parsing CSV file: {exc}", file=sys.stderr)
        sys.exit(1)
    except UnicodeDecodeError as exc:
        print(f"Error reading file encoding: {exc}", file=sys.stderr)
        sys.exit(1)


def identify_numeric_columns(fieldnames: list[str], rows: list[dict[str, str]]) -> list[str]:
    """
    A column counts as numeric if at least half of its non-empty values
    can be parsed as a float. This lets a column survive a few stray
    typos or missing entries without being excluded entirely.
    """
    numeric_cols = []
    for col in fieldnames:
        raw_values = [row.get(col) for row in rows]
        non_empty = [v for v in raw_values if v is not None and v.strip() != ""]
        if not non_empty:
            continue
        numeric_count = sum(1 for v in non_empty if is_number(v))
        if numeric_count > 0 and numeric_count >= len(non_empty) / 2:
            numeric_cols.append(col)
    return numeric_cols


def compute_stats(values: list[float]) -> dict[str, float | int | None]:
    """Compute count, mean, median, and standard deviation for a list of floats."""
    result: dict[str, float | int | None] = {
        "count": len(values),
        "mean": None,
        "median": None,
        "stdev": None,
    }
    if not values:
        return result

    result["mean"] = statistics.mean(values)
    result["median"] = statistics.median(values)
    # Sample stdev needs at least 2 points; report 0.0 for a single value.
    result["stdev"] = statistics.stdev(values) if len(values) >= 2 else 0.0

    return result


def main() -> None:
    fieldnames, rows = load_csv(CSV_FILENAME)

    if not rows:
        print(f"'{CSV_FILENAME}' has a header row but no data rows.")
        return

    numeric_cols = identify_numeric_columns(fieldnames, rows)

    if not numeric_cols:
        print("No numeric columns were found in the CSV file.")
        return

    print(f"Loaded '{CSV_FILENAME}': {len(rows)} rows, {len(fieldnames)} columns.")
    print(f"Numeric columns detected: {', '.join(numeric_cols)}\n")

    header = (
        f"{'Column':<20}{'Count':>8}{'Skipped':>10}"
        f"{'Mean':>14}{'Median':>14}{'StdDev':>14}"
    )
    print(header)
    print("-" * len(header))

    for col in numeric_cols:
        raw_values = [row.get(col) for row in rows]
        numeric_values = [float(v) for v in raw_values if is_number(v)]
        skipped = len(raw_values) - len(numeric_values)

        stats = compute_stats(numeric_values)

        mean_str = f"{stats['mean']:.4f}" if stats["mean"] is not None else "N/A"
        median_str = f"{stats['median']:.4f}" if stats["median"] is not None else "N/A"
        stdev_str = f"{stats['stdev']:.4f}" if stats["stdev"] is not None else "N/A"

        print(
            f"{col:<20}{stats['count']:>8}{skipped:>10}"
            f"{mean_str:>14}{median_str:>14}{stdev_str:>14}"
        )


if __name__ == "__main__":
    main()
