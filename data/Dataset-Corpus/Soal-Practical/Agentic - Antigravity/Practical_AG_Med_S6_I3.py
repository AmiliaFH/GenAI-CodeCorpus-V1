#!/usr/bin/env python3
"""
log_processor.py — Processes .log files in a directory and extracts error patterns.

Usage:
    python log_processor.py <directory>
    python log_processor.py /var/logs
    python log_processor.py . --verbose
"""

import argparse
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path


# ---------------------------------------------------------------------------
# Regex: matches lines like:
#   2024-01-15 08:23:11,042 [ERROR] Failed to connect to database
#   2024-01-15T08:23:11 ERROR  Failed to connect to database
#   [2024-01-15 08:23:11] WARNING Something went wrong
# ---------------------------------------------------------------------------
LOG_PATTERN = re.compile(
    r"""
    (?:\[)?                                             # optional opening bracket
    (?P<timestamp>
        \d{4}-\d{2}-\d{2}                              # date  YYYY-MM-DD
        [T\s]                                           # separator (T or space)
        \d{2}:\d{2}:\d{2}                              # time  HH:MM:SS
        (?:[,\.]\d+)?                                   # optional milliseconds
    )
    (?:\])?                                             # optional closing bracket
    \s*
    (?:\[)?
    (?P<level>DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL|FATAL|NOTICE|TRACE)
    (?:\])?
    \s+
    (?P<message>.+)
    """,
    re.VERBOSE | re.IGNORECASE,
)

# Canonical names for aliased levels
LEVEL_ALIASES: dict[str, str] = {
    "WARN": "WARNING",
    "FATAL": "CRITICAL",
}

# Display order for the summary (most severe first)
LEVEL_ORDER = ["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTICE", "TRACE"]


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------
@dataclass
class LogEntry:
    timestamp: str
    level: str
    message: str
    source_file: Path
    line_number: int


@dataclass
class FileStats:
    path: Path
    total_lines: int = 0
    matched_lines: int = 0
    level_counts: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    parse_errors: int = 0


# ---------------------------------------------------------------------------
# Core processing
# ---------------------------------------------------------------------------
def parse_log_file(path: Path, verbose: bool = False) -> FileStats:
    """Parse a single .log file and return per-file statistics."""
    stats = FileStats(path=path)

    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for lineno, raw_line in enumerate(fh, start=1):
                stats.total_lines += 1
                line = raw_line.rstrip()

                if not line:
                    continue

                match = LOG_PATTERN.search(line)
                if match:
                    level = match.group("level").upper()
                    level = LEVEL_ALIASES.get(level, level)
                    stats.level_counts[level] += 1
                    stats.matched_lines += 1
                else:
                    stats.parse_errors += 1
                    if verbose:
                        print(
                            f"  [no match] {path.name}:{lineno}: {line[:80]}",
                            file=sys.stderr,
                        )

    except OSError as exc:
        print(f"  [ERROR] Could not read {path}: {exc}", file=sys.stderr)

    return stats


def collect_log_files(directory: Path) -> list[Path]:
    """Recursively find all .log files under *directory*."""
    return sorted(directory.rglob("*.log"))


# ---------------------------------------------------------------------------
# Report rendering
# ---------------------------------------------------------------------------
def render_report(
    all_stats: list[FileStats],
    directory: Path,
) -> None:
    """Print a formatted summary report to stdout."""
    # Aggregate across files
    global_counts: dict[str, int] = defaultdict(int)
    total_lines = 0
    total_matched = 0
    total_unmatched = 0

    for stats in all_stats:
        total_lines += stats.total_lines
        total_matched += stats.matched_lines
        total_unmatched += stats.parse_errors
        for level, count in stats.level_counts.items():
            global_counts[level] += count

    total_events = sum(global_counts.values())

    # ── Header ──────────────────────────────────────────────────────────────
    width = 60
    print("=" * width)
    print("  LOG ANALYSIS REPORT")
    print(f"  Directory : {directory.resolve()}")
    print(f"  Files     : {len(all_stats)}")
    print(f"  Total lines: {total_lines:,}  |  matched: {total_matched:,}  |  unmatched: {total_unmatched:,}")
    print("=" * width)

    if not all_stats:
        print("  No .log files found.")
        print("=" * width)
        return

    # ── Per-level summary ────────────────────────────────────────────────────
    print("\n  EVENTS BY LOG LEVEL")
    print(f"  {'Level':<12} {'Count':>8}  {'Share':>7}  Bar")
    print("  " + "-" * 50)

    # Levels that actually appear, plus any missing LEVEL_ORDER entries
    ordered = [lvl for lvl in LEVEL_ORDER if lvl in global_counts]
    extras  = [lvl for lvl in sorted(global_counts) if lvl not in LEVEL_ORDER]
    for level in ordered + extras:
        count = global_counts[level]
        pct   = (count / total_events * 100) if total_events else 0
        bar   = "█" * min(int(pct / 2), 25)  # max 25 chars wide
        print(f"  {level:<12} {count:>8,}  {pct:>6.1f}%  {bar}")

    print("  " + "-" * 50)
    print(f"  {'TOTAL':<12} {total_events:>8,}")

    # ── Per-file breakdown ───────────────────────────────────────────────────
    print("\n  PER-FILE BREAKDOWN")
    print(f"  {'File':<35} {'Lines':>7}  {'Matched':>8}  {'Errors':>7}")
    print("  " + "-" * 62)

    for stats in all_stats:
        name = stats.path.name
        if len(name) > 34:
            name = "…" + name[-33:]
        print(
            f"  {name:<35} {stats.total_lines:>7,}  "
            f"{stats.matched_lines:>8,}  {stats.parse_errors:>7,}"
        )

        # Indent per-level counts for this file
        file_total = sum(stats.level_counts.values())
        for level in ordered + extras:
            cnt = stats.level_counts.get(level, 0)
            if cnt:
                pct = (cnt / file_total * 100) if file_total else 0
                print(f"    {'':3}{level:<10} {cnt:>6,}  ({pct:.1f}%)")

    # ── Footer ───────────────────────────────────────────────────────────────
    print("\n" + "=" * width)
    print("  Done.")
    print("=" * width)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Process .log files in a directory and report error patterns.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Path to the directory containing .log files.",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Print unmatched lines to stderr for debugging.",
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    directory: Path = args.directory

    if not directory.exists():
        print(f"[ERROR] Directory not found: {directory}", file=sys.stderr)
        return 2
    if not directory.is_dir():
        print(f"[ERROR] Path is not a directory: {directory}", file=sys.stderr)
        return 2

    log_files = collect_log_files(directory)

    if not log_files:
        print(f"[WARNING] No .log files found in: {directory}", file=sys.stderr)
        render_report([], directory)
        return 0

    print(f"Found {len(log_files)} log file(s). Parsing …\n", file=sys.stderr)

    all_stats: list[FileStats] = []
    for path in log_files:
        if args.verbose:
            print(f"  → {path}", file=sys.stderr)
        stats = parse_log_file(path, verbose=args.verbose)
        all_stats.append(stats)

    render_report(all_stats, directory)
    return 0


if __name__ == "__main__":
    sys.exit(main())
