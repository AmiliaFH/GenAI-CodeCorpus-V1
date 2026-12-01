#!/usr/bin/env python3
"""
log_aggregator.py — Python 3.11 log aggregator with critical pattern detection and alerting.

Usage:
    python log_aggregator.py <directory_path> [--alert-cmd <template>] [--dry-run]

Alert command template uses {line}, {file}, {severity}, {timestamp} placeholders.
Default: echo "[ALERT] {severity} in {file}: {line}"

⚠  Security note: shell=True + user-supplied log content can enable command injection.
   Always sanitise or quote log content before production use (see _sanitise()).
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
    raw_line: str
    severity: str
    timestamp: str | None
    message: str


@dataclass
class AggregationReport:
    scanned_files: list[Path] = field(default_factory=list)
    matches_by_severity: dict[str, list[LogMatch]] = field(
        default_factory=lambda: defaultdict(list)
    )
    alert_results: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Regex — nested structure for readability; compiled once at module level
# ---------------------------------------------------------------------------

# Captures optional ISO-ish timestamp, severity (CRITICAL/ERROR/WARNING/INFO),
# optional source token (module:lineno), and the remainder as the message.
_SEVERITY_PATTERN = re.compile(
    r"""
    (?:                                         # optional timestamp block
        (?P<timestamp>
            \d{4}-\d{2}-\d{2}                  # date
            (?:[T ]\d{2}:\d{2}:\d{2}           # time
                (?:\.\d+)?                      # optional fractional seconds
                (?:Z|[+-]\d{2}:?\d{2})?         # optional timezone
            )?
        )
        [\s,]+                                  # separator after timestamp
    )?
    (?:\[?                                      # optional bracket
        (?P<severity>CRITICAL|ERROR|WARNING|INFO|DEBUG)
    \]?)                                        # optional closing bracket
    (?:                                         # optional source location
        \s+
        (?P<source>
            [\w.<>]+                            # module / class name
            (?::\d+)?                           # optional :lineno
        )
    )?
    [\s:\-–]+                                   # separator before message
    (?P<message>.+)                             # actual log message
    """,
    re.VERBOSE | re.IGNORECASE,
)

# Secondary pattern to catch bare severities embedded mid-line, e.g. exception dumps.
_EMBEDDED_SEVERITY = re.compile(
    r"\b(?P<severity>CRITICAL|ERROR)\b", re.IGNORECASE
)

ALERT_SEVERITIES = {"CRITICAL", "ERROR"}


# ---------------------------------------------------------------------------
# Core scanning logic
# ---------------------------------------------------------------------------

def scan_log_file(path: Path) -> list[LogMatch]:
    """Parse a single .log file and return all severity matches."""
    matches: list[LogMatch] = []
    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for lineno, raw in enumerate(fh, start=1):
                line = raw.rstrip("\n")
                m = _SEVERITY_PATTERN.search(line)
                if m:
                    severity = m.group("severity").upper()
                    matches.append(LogMatch(
                        file=path,
                        line_number=lineno,
                        raw_line=line,
                        severity=severity,
                        timestamp=m.group("timestamp"),
                        message=(m.group("message") or "").strip(),
                    ))
                else:
                    # Fallback: look for bare CRITICAL/ERROR anywhere in line
                    em = _EMBEDDED_SEVERITY.search(line)
                    if em:
                        matches.append(LogMatch(
                            file=path,
                            line_number=lineno,
                            raw_line=line,
                            severity=em.group("severity").upper(),
                            timestamp=None,
                            message=line.strip(),
                        ))
    except OSError as exc:
        raise RuntimeError(f"Cannot read {path}: {exc}") from exc
    return matches


def collect_log_files(directory: Path) -> list[Path]:
    """Recursively collect all .log files under *directory*."""
    return sorted(directory.rglob("*.log"))


# ---------------------------------------------------------------------------
# Alert dispatch
# ---------------------------------------------------------------------------

def _sanitise(text: str) -> str:
    """
    Remove shell-special characters from a log line before interpolation.
    This is a best-effort guard; for high-security environments, avoid
    shell=True entirely and pass argv lists directly.
    """
    # Strip characters that have special meaning to most POSIX shells.
    dangerous = set('`$(){}[]|;&<>!#\\\'"')
    return "".join(ch if ch not in dangerous else "_" for ch in text)


def fire_alert(match: LogMatch, cmd_template: str, dry_run: bool) -> dict:
    """Build the alert command, execute it, and return a result dict."""
    safe_line = _sanitise(match.raw_line)
    safe_msg  = _sanitise(match.message)

    cmd = cmd_template.format(
        line=safe_line,
        message=safe_msg,
        file=str(match.file),
        severity=match.severity,
        timestamp=match.timestamp or "N/A",
        lineno=match.line_number,
    )

    result = {
        "severity": match.severity,
        "file": str(match.file),
        "line_number": match.line_number,
        "cmd": cmd,
        "dry_run": dry_run,
        "returncode": None,
        "stdout": "",
        "stderr": "",
        "error": None,
    }

    if dry_run:
        return result

    try:
        proc = subprocess.run(
            cmd,
            shell=True,          # required by spec; see _sanitise() above
            capture_output=True,
            text=True,
            timeout=10,
        )
        result["returncode"] = proc.returncode
        result["stdout"] = proc.stdout.strip()
        result["stderr"] = proc.stderr.strip()
    except subprocess.TimeoutExpired:
        result["error"] = "Alert command timed out after 10 s"
    except OSError as exc:
        result["error"] = str(exc)

    return result


# ---------------------------------------------------------------------------
# Aggregation entry point
# ---------------------------------------------------------------------------

def aggregate(
    directory: Path,
    alert_cmd: str,
    dry_run: bool,
) -> AggregationReport:
    report = AggregationReport()

    log_files = collect_log_files(directory)
    if not log_files:
        report.errors.append(f"No .log files found under {directory}")
        return report

    report.scanned_files = log_files

    for path in log_files:
        try:
            file_matches = scan_log_file(path)
        except RuntimeError as exc:
            report.errors.append(str(exc))
            continue

        for match in file_matches:
            report.matches_by_severity[match.severity].append(match)
            if match.severity in ALERT_SEVERITIES:
                alert_result = fire_alert(match, alert_cmd, dry_run)
                report.alert_results.append(alert_result)

    return report


# ---------------------------------------------------------------------------
# Report formatting
# ---------------------------------------------------------------------------

SEVERITY_ORDER = ["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"]
SEVERITY_COLOUR = {
    "CRITICAL": "\033[1;31m",   # bold red
    "ERROR":    "\033[31m",     # red
    "WARNING":  "\033[33m",     # yellow
    "INFO":     "\033[32m",     # green
    "DEBUG":    "\033[36m",     # cyan
}
_RESET = "\033[0m"


def _colour(severity: str, text: str, use_colour: bool) -> str:
    if not use_colour:
        return text
    return f"{SEVERITY_COLOUR.get(severity, '')}{text}{_RESET}"


def print_report(report: AggregationReport, use_colour: bool = True) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sep = "=" * 72

    print(f"\n{sep}")
    print(f"  LOG AGGREGATOR REPORT  —  generated {now}")
    print(sep)

    # --- Files scanned ---
    print(f"\n{'Files scanned':.<40} {len(report.scanned_files)}")
    for f in report.scanned_files:
        print(f"    • {f}")

    # --- Errors during scanning ---
    if report.errors:
        print(f"\n⚠  Scan errors ({len(report.errors)}):")
        for err in report.errors:
            print(f"    {err}")

    # --- Summary table ---
    total = sum(len(v) for v in report.matches_by_severity.values())
    print(f"\n{'─' * 72}")
    print(f"  SUMMARY  ({total} total matches)")
    print(f"{'─' * 72}")
    print(f"  {'Severity':<12}  {'Count':>6}  {'Sample message'}")
    print(f"  {'-'*12}  {'-'*6}  {'-'*46}")

    for sev in SEVERITY_ORDER:
        items = report.matches_by_severity.get(sev, [])
        if not items:
            continue
        sample = items[0].message[:46] + ("…" if len(items[0].message) > 46 else "")
        label = _colour(sev, f"{sev:<12}", use_colour)
        print(f"  {label}  {len(items):>6}  {sample}")

    # --- Per-severity detail ---
    for sev in SEVERITY_ORDER:
        items = report.matches_by_severity.get(sev, [])
        if not items:
            continue
        header = _colour(sev, f"\n── {sev} ({len(items)}) ", use_colour)
        print(header + "─" * max(0, 55 - len(sev) - len(str(len(items)))))
        for m in items:
            ts = f"[{m.timestamp}] " if m.timestamp else ""
            print(f"  {m.file.name}:{m.line_number:>5}  {ts}{m.message[:80]}")

    # --- Alert summary ---
    if report.alert_results:
        print(f"\n{'─' * 72}")
        print(f"  ALERTS FIRED  ({len(report.alert_results)})")
        print(f"{'─' * 72}")
        failed = [r for r in report.alert_results if r.get("error") or r.get("returncode")]
        for r in report.alert_results:
            status = "DRY-RUN" if r["dry_run"] else (
                "OK" if r["returncode"] == 0 else f"EXIT {r['returncode']}"
            )
            if r.get("error"):
                status = f"ERR: {r['error']}"
            sev_label = _colour(r["severity"], r["severity"], use_colour)
            print(f"  [{status:>10}]  {sev_label}  {Path(r['file']).name}:{r['line_number']}")
            if r["stdout"]:
                print(f"               stdout: {r['stdout'][:60]}")
        if failed:
            print(f"\n  ⚠  {len(failed)} alert(s) failed or exited non-zero.")

    print(f"\n{sep}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

DEFAULT_ALERT_CMD = 'echo "[ALERT] {severity} @ {file}:{lineno} — {message}"'


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Scan .log files for CRITICAL/ERROR patterns and trigger alerts.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("directory", type=Path, help="Directory to scan for .log files")
    p.add_argument(
        "--alert-cmd",
        default=DEFAULT_ALERT_CMD,
        metavar="TEMPLATE",
        help=(
            "Shell command template for CRITICAL/ERROR alerts. "
            "Placeholders: {line} {message} {file} {severity} {timestamp} {lineno}. "
            f"Default: {DEFAULT_ALERT_CMD!r}"
        ),
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Parse and report without executing any alert commands.",
    )
    p.add_argument(
        "--no-colour",
        action="store_true",
        help="Disable ANSI colour codes in output.",
    )
    return p


def main() -> int:
    args = build_parser().parse_args()

    directory: Path = args.directory.expanduser().resolve()
    if not directory.is_dir():
        print(f"Error: {directory} is not a directory.", file=sys.stderr)
        return 2

    report = aggregate(
        directory=directory,
        alert_cmd=args.alert_cmd,
        dry_run=args.dry_run,
    )

    use_colour = not args.no_colour and sys.stdout.isatty()
    print_report(report, use_colour=use_colour)

    # Exit 1 if any CRITICAL or ERROR was found (useful for CI pipelines).
    critical_or_error = bool(
        report.matches_by_severity.get("CRITICAL")
        or report.matches_by_severity.get("ERROR")
    )
    return 1 if critical_or_error else 0


if __name__ == "__main__":
    sys.exit(main())
