"""
describe_csv.py
---------------
Reads 'data.csv' and computes descriptive statistics (mean, median, std dev)
for every numeric column, handling missing / non-numeric values gracefully.

Requirements: Python 3.11+  |  Standard library only (csv, statistics, pathlib)
"""

import csv
import statistics
import pathlib
import sys
from collections import defaultdict


# ── Configuration ────────────────────────────────────────────────────────────

CSV_FILE = pathlib.Path("data.csv")


# ── Helpers ───────────────────────────────────────────────────────────────────

def try_float(value: str) -> float | None:
    """Return float if *value* can be parsed; otherwise return None."""
    try:
        return float(value.strip())
    except (ValueError, AttributeError):
        return None


def load_columns(path: pathlib.Path) -> dict[str, list[float]]:
    """
    Parse *path* as CSV and collect numeric values per column.

    Returns a mapping of  column_name -> [float, ...]  containing only the
    rows where the cell was a valid number.  Columns with zero numeric rows
    are excluded from the result.
    """
    if not path.exists():
        sys.exit(f"[ERROR] File not found: {path.resolve()}")

    raw: dict[str, list[float]] = defaultdict(list)
    skipped: dict[str, int] = defaultdict(int)

    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)

        if reader.fieldnames is None:
            sys.exit("[ERROR] CSV file appears to be empty or has no header row.")

        for row_num, row in enumerate(reader, start=2):   # row 1 = header
            for col, cell in row.items():
                parsed = try_float(cell)
                if parsed is None:
                    skipped[col] += 1
                else:
                    raw[col].append(parsed)

    # Keep only columns that contain at least one numeric value
    numeric_cols = {col: vals for col, vals in raw.items() if vals}

    if skipped:
        skipped_summary = ", ".join(
            f"'{c}': {n}" for c, n in skipped.items() if c in numeric_cols and n
        )
        if skipped_summary:
            print(f"[INFO] Non-numeric / missing cells skipped — {skipped_summary}\n")

    return numeric_cols


def compute_stats(values: list[float]) -> dict[str, float]:
    """Return mean, median, population std-dev and sample std-dev for *values*."""
    n = len(values)
    mean   = statistics.mean(values)
    median = statistics.median(values)
    pstdev = statistics.pstdev(values)               # population  σ
    sstdev = statistics.stdev(values) if n > 1 else float("nan")  # sample  s

    return {
        "count":       n,
        "mean":        mean,
        "median":      median,
        "std (pop)":   pstdev,
        "std (sample)": sstdev,
        "min":         min(values),
        "max":         max(values),
    }


# ── Presentation ──────────────────────────────────────────────────────────────

def print_report(results: dict[str, dict[str, float]]) -> None:
    """Pretty-print the statistics table."""
    if not results:
        print("[WARN] No numeric columns found in the CSV.")
        return

    STAT_LABELS = ["count", "mean", "median", "std (pop)", "std (sample)", "min", "max"]

    # Dynamic column width
    col_width  = max(len(c) for c in results) + 2
    val_width  = 14
    label_width = max(len(s) for s in STAT_LABELS) + 1

    separator = "─" * (label_width + (col_width + val_width) * len(results) + 1)

    # Header row
    header = f"{'Statistic':<{label_width}}" + "".join(
        f"{col:>{col_width + val_width}}" for col in results
    )
    print("\n" + "=" * len(separator))
    print("  Descriptive Statistics")
    print("=" * len(separator))
    print(header)
    print(separator)

    # Data rows
    for label in STAT_LABELS:
        row = f"{label:<{label_width}}"
        for stats in results.values():
            val = stats[label]
            if label == "count":
                row += f"{int(val):>{col_width + val_width}}"
            elif val != val:   # NaN check
                row += f"{'N/A':>{col_width + val_width}}"
            else:
                row += f"{val:>{col_width + val_width}.4f}"
        print(row)

    print(separator)
    print(f"\n  Columns analysed : {len(results)}")
    print(f"  Source file      : {CSV_FILE.resolve()}\n")


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    print(f"Reading '{CSV_FILE}' …")
    columns = load_columns(CSV_FILE)
    results = {col: compute_stats(vals) for col, vals in columns.items()}
    print_report(results)


if __name__ == "__main__":
    main()
