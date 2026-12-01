#!/usr/bin/env python3
"""
log_processor.py — Python 3.11 log file analysis tool.

Usage:
    python log_processor.py <directory>

Scans all .log files in <directory>, extracts structured fields via regex,
aggregates counts per log level, and prints a formatted summary report.

Expected log line format:
    2024-01-15 08:23:01,456 [ERROR] Some message here
    2024-01-15 08:23:01,456 ERROR   Some message here  (space-separated variant)
"""

import argparse
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path


# ---------------------------------------------------------------------------
# Regex — handles common log formats:
#   2024-01-15 08:23:01,456 [ERROR]   message
#   2024-01-15T08:23:01.456 ERROR     message
#   2024-01-15 08:23:01     [WARNING] message
# ---------------------------------------------------------------------------
LOG_PATTERN = re.compile(
    r"(?P<timestamp>\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}[,.]?\d*)"
    r"\s+"
    r"\[?(?P<level>DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL|FATAL)\]?"
    r"\s+"
    r"(?P<message>.+)",
    re.IGNORECASE,
)

# Canonical names for display
_LEVEL_ALIAS = {"WARN": "WARNING", "FATAL": "CRITICAL"}

# Display order (most severe first)
LEVEL_ORDER = ["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"]


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------
@dataclass
class FileStats:
    path: Path
    total_lines: int = 0
    matched_lines: int = 0
    level_counts: dict[str, int] = field(default_factory=lambda: defaultdict(int))


@dataclass
class AggregateStats:
    files_processed: int = 0
    files_with_errors: list[str] = field(default_factory=list)
    total_lines: int = 0
    matched_lines: int = 0
    level_counts: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    per_file: list[FileStats] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------
def find_log_files(directory: Path) -> list[Path]:
    """Return all .log files under *directory* (non-recursive)."""
    return sorted(directory.glob("*.log"))


def process_file(log_path: Path) -> FileStats:
    """Parse a single log file and return per-file statistics."""
    stats = FileStats(path=log_path)

    try:
        with log_path.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                stats.total_lines += 1
                line = line.rstrip("\n")
                match = LOG_PATTERN.search(line)
                if match:
                    level = match.group("level").upper()
                    level = _LEVEL_ALIAS.get(level, level)
                    stats.level_counts[level] += 1
                    stats.matched_lines += 1
    except OSError as exc:
        print(f"  [WARN] Could not read {log_path.name}: {exc}", file=sys.stderr)

    return stats


def aggregate(file_stats: list[FileStats]) -> AggregateStats:
    """Merge per-file results into aggregate totals."""
    agg = AggregateStats(files_processed=len(file_stats))
    for fs in file_stats:
        agg.total_lines += fs.total_lines
        agg.matched_lines += fs.matched_lines
        for level, count in fs.level_counts.items():
            agg.level_counts[level] += count
        agg.per_file.append(fs)
    return agg


# ---------------------------------------------------------------------------
# Report formatting
# ---------------------------------------------------------------------------
WIDTH = 64


def _bar(count: int, max_count: int, width: int = 20) -> str:
    if max_count == 0:
        return " " * width
    filled = round(count / max_count * width)
    return ("█" * filled).ljust(width)


def print_report(agg: AggregateStats) -> None:
    sep = "─" * WIDTH

    print()
    print("┌" + "─" * (WIDTH - 2) + "┐")
    title = " LOG ANALYSIS REPORT "
    pad_l = (WIDTH - 2 - len(title)) // 2
    pad_r = WIDTH - 2 - len(title) - pad_l
    print("│" + " " * pad_l + title + " " * pad_r + "│")
    print("└" + "─" * (WIDTH - 2) + "┘")

    print(f"\n{'Files scanned:':<28} {agg.files_processed}")
    print(f"{'Total lines read:':<28} {agg.total_lines:,}")
    print(f"{'Lines matched:':<28} {agg.matched_lines:,}")
    unmatched = agg.total_lines - agg.matched_lines
    print(f"{'Unmatched lines:':<28} {unmatched:,}")

    # --- Level summary table ---
    print(f"\n{sep}")
    print(f"  {'LEVEL':<12} {'COUNT':>8}   {'DISTRIBUTION'}")
    print(sep)

    max_count = max(agg.level_counts.values(), default=1)
    present_levels = [lv for lv in LEVEL_ORDER if agg.level_counts.get(lv, 0) > 0]
    # Include any unexpected levels not in our ordered list
    extra = sorted(k for k in agg.level_counts if k not in LEVEL_ORDER)
    for level in present_levels + extra:
        count = agg.level_counts[level]
        bar = _bar(count, max_count)
        print(f"  {level:<12} {count:>8,}   {bar}")

    print(sep)
    print(f"  {'TOTAL':<12} {agg.matched_lines:>8,}")

    # --- Per-file breakdown ---
    if agg.files_processed > 1:
        print(f"\n{sep}")
        print(f"  PER-FILE BREAKDOWN")
        print(sep)
        for fs in agg.per_file:
            errors = fs.level_counts.get("ERROR", 0) + fs.level_counts.get("CRITICAL", 0)
            warns = fs.level_counts.get("WARNING", 0)
            name = fs.path.name
            if len(name) > 30:
                name = "…" + name[-29:]
            print(f"  {name:<32}  E:{errors:>5,}  W:{warns:>5,}  total:{fs.matched_lines:>6,}")
        print(sep)

    print()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Aggregate error patterns from .log files in a directory.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Path to the directory containing .log files",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    directory: Path = args.directory.resolve()

    if not directory.exists():
        print(f"Error: directory not found: {directory}", file=sys.stderr)
        return 1
    if not directory.is_dir():
        print(f"Error: not a directory: {directory}", file=sys.stderr)
        return 1

    log_files = find_log_files(directory)
    if not log_files:
        print(f"No .log files found in {directory}", file=sys.stderr)
        return 1

    print(f"Processing {len(log_files)} log file(s) in: {directory}")

    file_stats: list[FileStats] = []
    for log_path in log_files:
        print(f"  → {log_path.name}")
        fs = process_file(log_path)
        file_stats.append(fs)

    agg = aggregate(file_stats)
    print_report(agg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
