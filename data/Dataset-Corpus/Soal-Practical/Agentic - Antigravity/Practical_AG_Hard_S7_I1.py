#!/usr/bin/env python3
"""
log_aggregator.py — Python 3.11 log aggregator with critical pattern detection and alerting.

Usage:
    python log_aggregator.py <directory_path> [--alert-cmd <template>] [--dry-run]

Examples:
    python log_aggregator.py /var/log
    python log_aggregator.py ./logs --alert-cmd "echo 'ALERT: {line}'"
    python log_aggregator.py ./logs --dry-run
"""

import argparse
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class LogMatch:
    file: Path
    line_number: int
    severity: str
    timestamp: str | None
    source: str | None
    message: str
    raw_line: str


@dataclass
class AggregationReport:
    scanned_files: list[Path] = field(default_factory=list)
    matches_by_severity: dict[str, list[LogMatch]] = field(
        default_factory=lambda: defaultdict(list)
    )
    alerts_triggered: int = 0
    alert_failures: int = 0
    scan_started: datetime = field(default_factory=datetime.now)

    @property
    def total_matches(self) -> int:
        return sum(len(v) for v in self.matches_by_severity.values())


# ---------------------------------------------------------------------------
# Regex — nested groups capturing timestamp, source, severity, and message
# ---------------------------------------------------------------------------

# Supports log lines in formats such as:
#   2024-01-15T12:34:56.789Z [CRITICAL] (module.sub) Connection lost: timeout
#   [ERROR] simple message
#   Jan 15 12:34:56 hostname kernel: CRITICAL disk failure

LOG_PATTERN = re.compile(
    r"""
    # Optional ISO / syslog timestamp (named group: ts)
    (?:
        (?P<ts>
            \d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?
            |
            (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}
        )
        \s+
    )?

    # Optional bracketed / bare host or process name (named group: src)
    (?:
        (?P<src>
            \[?[\w.\-]+\]?          # e.g. [app.core] or hostname
        )
        [\s:]+
    )?

    # Severity keyword — required; one of CRITICAL / ERROR / WARNING / INFO / DEBUG
    (?P<severity>CRITICAL|ERROR|WARNING|INFO|DEBUG)
    [\s:\-\]]*                      # flexible separator after severity

    # The rest of the line is the message (named group: msg)
    (?P<msg>.+)
    """,
    re.VERBOSE | re.IGNORECASE,
)

# Secondary pattern anchored to lines that begin with a severity keyword
# (catches simpler formats not matched above)
FALLBACK_PATTERN = re.compile(
    r"^(?P<severity>CRITICAL|ERROR|WARNING|INFO|DEBUG)\b[\s:\-]*(?P<msg>.+)$",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Core scanning logic
# ---------------------------------------------------------------------------

def scan_file(path: Path) -> list[LogMatch]:
    """Return all severity matches found in *path*."""
    matches: list[LogMatch] = []
    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for lineno, raw in enumerate(fh, start=1):
                line = raw.rstrip("\n\r")
                m = LOG_PATTERN.search(line) or FALLBACK_PATTERN.match(line)
                if m is None:
                    continue
                gd = m.groupdict()
                severity = gd["severity"].upper()
                matches.append(
                    LogMatch(
                        file=path,
                        line_number=lineno,
                        severity=severity,
                        timestamp=gd.get("ts"),
                        source=gd.get("src"),
                        message=(gd.get("msg") or "").strip(),
                        raw_line=line,
                    )
                )
    except PermissionError:
        print(f"  [WARN] Permission denied: {path}", file=sys.stderr)
    except OSError as exc:
        print(f"  [WARN] Cannot read {path}: {exc}", file=sys.stderr)
    return matches


# ---------------------------------------------------------------------------
# Alert execution
# ---------------------------------------------------------------------------

DEFAULT_ALERT_CMD = "echo '[LOG-ALERT] CRITICAL in {file} line {lineno}: {message}'"

_SHELL_DANGEROUS = re.compile(r"[`$<>|;&]")


def _sanitize_for_shell(text: str) -> str:
    """
    Strip characters that could cause shell injection when a matched log
    line is interpolated into a shell command.  The raw_line field from an
    attacker-controlled log file could otherwise execute arbitrary code.
    """
    return _SHELL_DANGEROUS.sub("", text).replace('"', "'").replace("\n", " ")


def trigger_alert(
    match: LogMatch,
    cmd_template: str,
    dry_run: bool = False,
) -> bool:
    """
    Interpolate *match* details into *cmd_template* and run via subprocess.
    Returns True on success.

    ⚠  SECURITY NOTE — shell=True with user-supplied data
    -----------------------------------------------------
    The raw log line is sanitised before interpolation, but callers should
    treat this as a best-effort defence.  Prefer a cmd_template that only
    embeds the file path and line number (both controlled by us), and avoid
    embedding raw log content in high-security environments.
    """
    safe_line = _sanitize_for_shell(match.raw_line)
    safe_msg = _sanitize_for_shell(match.message)

    cmd = cmd_template.format(
        file=match.file,
        lineno=match.line_number,
        severity=match.severity,
        message=safe_msg,
        line=safe_line,
        timestamp=match.timestamp or "N/A",
        source=match.source or "N/A",
    )

    if dry_run:
        print(f"  [DRY-RUN] Would run: {cmd}")
        return True

    try:
        result = subprocess.run(   # noqa: S602  (shell=True intentional)
            cmd,
            shell=True,            # required by spec; input is sanitised above
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode != 0:
            print(
                f"  [ALERT-FAIL] cmd exited {result.returncode}: {result.stderr.strip()!r}",
                file=sys.stderr,
            )
            return False
        if result.stdout.strip():
            print(f"  [ALERT] {result.stdout.strip()}")
        return True
    except subprocess.TimeoutExpired:
        print("  [ALERT-FAIL] Alert command timed out.", file=sys.stderr)
        return False
    except OSError as exc:
        print(f"  [ALERT-FAIL] {exc}", file=sys.stderr)
        return False


# ---------------------------------------------------------------------------
# Aggregation driver
# ---------------------------------------------------------------------------

def aggregate(
    directory: Path,
    alert_cmd: str = DEFAULT_ALERT_CMD,
    dry_run: bool = False,
) -> AggregationReport:
    """Scan all *.log files under *directory* and return an aggregated report."""
    report = AggregationReport()

    log_files = sorted(directory.rglob("*.log"))
    if not log_files:
        print(f"No .log files found under {directory}", file=sys.stderr)
        return report

    print(f"Scanning {len(log_files)} file(s) in {directory} …\n")

    for path in log_files:
        report.scanned_files.append(path)
        file_matches = scan_file(path)

        for match in file_matches:
            report.matches_by_severity[match.severity].append(match)

            if match.severity == "CRITICAL":
                ok = trigger_alert(match, alert_cmd, dry_run=dry_run)
                report.alerts_triggered += 1
                if not ok:
                    report.alert_failures += 1

    return report


# ---------------------------------------------------------------------------
# Report formatting
# ---------------------------------------------------------------------------

_SEV_ORDER = ("CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG")
_SEV_LABEL = {
    "CRITICAL": "🔴 CRITICAL",
    "ERROR":    "🟠 ERROR   ",
    "WARNING":  "🟡 WARNING ",
    "INFO":     "🔵 INFO    ",
    "DEBUG":    "⚪ DEBUG   ",
}


def print_report(report: AggregationReport) -> None:
    width = 72
    bar = "─" * width

    print(f"\n{'═' * width}")
    print(f"  LOG AGGREGATION REPORT")
    print(f"  Generated : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Files scanned : {len(report.scanned_files)}")
    print(f"  Total matches : {report.total_matches}")
    print(f"  Alerts triggered : {report.alerts_triggered}"
          + (f"  ({report.alert_failures} failed)" if report.alert_failures else ""))
    print(f"{'═' * width}\n")

    if not report.total_matches:
        print("  No patterns matched.\n")
        return

    for sev in _SEV_ORDER:
        matches = report.matches_by_severity.get(sev, [])
        if not matches:
            continue

        label = _SEV_LABEL.get(sev, sev)
        print(f"{label}  [{len(matches)} occurrence(s)]")
        print(bar)

        # Group by file for readability
        by_file: dict[Path, list[LogMatch]] = defaultdict(list)
        for m in matches:
            by_file[m.file].append(m)

        for fpath, file_matches in by_file.items():
            print(f"  📄 {fpath}  ({len(file_matches)} match(es))")
            for m in file_matches:
                ts_part = f"[{m.timestamp}] " if m.timestamp else ""
                src_part = f"({m.source}) " if m.source else ""
                truncated = (m.message[:70] + "…") if len(m.message) > 70 else m.message
                print(f"    line {m.line_number:>5}: {ts_part}{src_part}{truncated}")
        print()

    print("─" * width)
    summary_parts = [
        f"{sev}: {len(report.matches_by_severity[sev])}"
        for sev in _SEV_ORDER
        if sev in report.matches_by_severity
    ]
    print("  Summary — " + "  |  ".join(summary_parts))
    print(f"{'─' * width}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scan .log files for severity patterns, trigger alerts on CRITICAL hits.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Directory to scan recursively for *.log files.",
    )
    parser.add_argument(
        "--alert-cmd",
        default=DEFAULT_ALERT_CMD,
        metavar="TEMPLATE",
        help=(
            "Shell command template for CRITICAL alerts. "
            "Available placeholders: {file}, {lineno}, {severity}, "
            "{message}, {line}, {timestamp}, {source}. "
            f"Default: {DEFAULT_ALERT_CMD!r}"
        ),
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print alert commands without executing them.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    directory: Path = args.directory.expanduser().resolve()
    if not directory.is_dir():
        parser.error(f"Not a directory: {directory}")

    report = aggregate(
        directory=directory,
        alert_cmd=args.alert_cmd,
        dry_run=args.dry_run,
    )
    print_report(report)

    # Exit 1 if any CRITICAL or ERROR found (useful in CI pipelines)
    has_critical = bool(
        report.matches_by_severity.get("CRITICAL")
        or report.matches_by_severity.get("ERROR")
    )
    return 1 if has_critical else 0


if __name__ == "__main__":
    sys.exit(main())
