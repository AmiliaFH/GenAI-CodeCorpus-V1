#!/usr/bin/env python3.11
"""
log_aggregator.py — Scan a directory of .log files, detect CRITICAL/ERROR
patterns, fire shell alerts for CRITICAL hits, and print a summary report.

Usage:
    python3.11 log_aggregator.py <log_directory>
"""

import argparse
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Pattern configuration
# ---------------------------------------------------------------------------

# Nested regex: captures an optional ISO-8601 timestamp, a severity token
# (CRITICAL / ERROR), an optional [source] tag, and the remainder as message.
LOG_PATTERN = re.compile(
    r"""
    (?:                                         # optional timestamp block
        (?P<timestamp>
            \d{4}-\d{2}-\d{2}                  # date  YYYY-MM-DD
            [T\s]                               # separator
            \d{2}:\d{2}:\d{2}                  # time  HH:MM:SS
            (?:[.,]\d{1,6})?                    # optional sub-seconds
            (?:Z|[+-]\d{2}:?\d{2})?            # optional timezone
        )
        [\s,|;-]+                               # flexible separator
    )?
    (?P<severity>CRITICAL|ERROR)                # severity (required)
    (?:                                         # optional [source] block
        [\s]*
        \[(?P<source>[^\]]{1,64})\]
    )?
    [\s:—-]*                                    # flexible separator
    (?P<message>.+)                             # rest of line = message
    """,
    re.VERBOSE | re.IGNORECASE,
)

# Sub-pattern: escalate if the message itself matches any of these phrases
CRITICAL_ESCALATE_RE = re.compile(
    r"out\s+of\s+memory|segfault|kernel\s+panic|disk\s+full|"
    r"unhandled\s+exception|fatal|abort|oom\s+killer|stack\s+overflow",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Alert command template
# Shell command executed for every CRITICAL match.
# {severity}, {source}, {message}, {filepath}, {lineno} are substituted.
# Modify this string to route to PagerDuty, Slack webhook, etc.
# ---------------------------------------------------------------------------
ALERT_CMD_TEMPLATE = (
    "echo '[ALERT] {severity} in {filepath}:{lineno} "
    "| src={source} | {message}'"
)


# ---------------------------------------------------------------------------
# Core helpers
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Aggregate .log files and alert on CRITICAL/ERROR patterns."
    )
    parser.add_argument(
        "log_dir",
        type=Path,
        help="Directory containing .log files to scan (searched recursively).",
    )
    parser.add_argument(
        "--recursive", "-r",
        action="store_true",
        default=True,
        help="Recurse into sub-directories (default: True).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print alert commands instead of executing them.",
    )
    parser.add_argument(
        "--max-alerts",
        type=int,
        default=50,
        metavar="N",
        help="Maximum number of shell alerts to fire per run (default: 50).",
    )
    return parser.parse_args()


def iter_log_files(log_dir: Path, recursive: bool):
    """Yield .log Paths under log_dir."""
    glob = log_dir.rglob("*.log") if recursive else log_dir.glob("*.log")
    for p in sorted(glob):
        if p.is_file():
            yield p


def sanitize_for_shell(text: str) -> str:
    """
    Remove characters that could break a single-quoted shell argument.
    Single-quotes are stripped; everything else is kept as-is.
    (For production use, prefer shlex.quote on each fragment.)
    """
    return text.replace("'", "").replace('"', "").replace("\n", " ").strip()


def fire_alert(
    *,
    severity: str,
    source: str,
    message: str,
    filepath: Path,
    lineno: int,
    dry_run: bool,
) -> tuple[bool, str]:
    """Build and (optionally) execute the alert shell command."""
    cmd = ALERT_CMD_TEMPLATE.format(
        severity=sanitize_for_shell(severity),
        source=sanitize_for_shell(source or "unknown"),
        message=sanitize_for_shell(message)[:200],   # cap length
        filepath=sanitize_for_shell(str(filepath)),
        lineno=lineno,
    )
    if dry_run:
        print(f"    [DRY-RUN] Would execute: {cmd}")
        return True, cmd

    try:
        result = subprocess.run(
            cmd,
            shell=True,           # intentional — template drives the command
            capture_output=True,
            text=True,
            timeout=10,
        )
        success = result.returncode == 0
        output = (result.stdout or result.stderr or "").strip()
        return success, output
    except subprocess.TimeoutExpired:
        return False, "alert command timed out"
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)


# ---------------------------------------------------------------------------
# Main scanning logic
# ---------------------------------------------------------------------------

def scan_file(
    filepath: Path,
    findings: dict[str, list[dict]],
    alert_count: list[int],       # mutable counter passed by reference
    max_alerts: int,
    dry_run: bool,
) -> int:
    """Scan one file; populate findings; return number of matched lines."""
    matched = 0
    try:
        with filepath.open(encoding="utf-8", errors="replace") as fh:
            for lineno, raw_line in enumerate(fh, start=1):
                line = raw_line.rstrip()
                m = LOG_PATTERN.search(line)
                if not m:
                    continue

                severity  = m.group("severity").upper()
                source    = m.group("source") or ""
                message   = m.group("message").strip()
                timestamp = m.group("timestamp") or ""
                escalated = bool(CRITICAL_ESCALATE_RE.search(message))

                record = {
                    "file":      filepath,
                    "lineno":    lineno,
                    "timestamp": timestamp,
                    "severity":  severity,
                    "source":    source,
                    "message":   message,
                    "escalated": escalated,
                    "raw":       line,
                }
                findings[severity].append(record)
                matched += 1

                # Fire alert for every CRITICAL (or escalated ERROR)
                if severity == "CRITICAL" or (severity == "ERROR" and escalated):
                    if alert_count[0] < max_alerts:
                        alert_count[0] += 1
                        ok, out = fire_alert(
                            severity=severity,
                            source=source,
                            message=message,
                            filepath=filepath,
                            lineno=lineno,
                            dry_run=dry_run,
                        )
                        record["alert_ok"]  = ok
                        record["alert_out"] = out
    except PermissionError:
        print(f"  [WARN] Permission denied: {filepath}", file=sys.stderr)
    except OSError as exc:
        print(f"  [WARN] Cannot read {filepath}: {exc}", file=sys.stderr)
    return matched


# ---------------------------------------------------------------------------
# Report rendering
# ---------------------------------------------------------------------------

SEVERITY_ORDER = ["CRITICAL", "ERROR"]
SEV_COLOUR = {          # ANSI — gracefully ignored on terminals that don't support it
    "CRITICAL": "\033[1;31m",   # bold red
    "ERROR":    "\033[0;31m",   # red
    "RESET":    "\033[0m",
}


def _c(text: str, code: str) -> str:
    """Wrap text in an ANSI colour code if stdout is a tty."""
    if sys.stdout.isatty():
        return f"{code}{text}{SEV_COLOUR['RESET']}"
    return text


def print_report(
    findings: dict[str, list[dict]],
    files_scanned: int,
    total_matched: int,
    alert_count: int,
    elapsed: float,
    log_dir: Path,
) -> None:
    width = 72
    bar = "═" * width

    print(f"\n{'╔' + bar + '╗'}")
    print(f"║{'LOG AGGREGATOR REPORT':^{width}}║")
    print(f"{'╠' + bar + '╣'}")
    print(f"║  Directory  : {str(log_dir):<{width - 15}}║")
    print(f"║  Scanned    : {files_scanned} file(s){'':<{width - 15 - len(str(files_scanned))}}║")
    print(f"║  Matches    : {total_matched}{'':<{width - 13 - len(str(total_matched))}}║")
    print(f"║  Alerts sent: {alert_count}{'':<{width - 14 - len(str(alert_count))}}║")
    print(f"║  Elapsed    : {elapsed:.2f}s{'':<{width - 13 - len(f'{elapsed:.2f}')}}║")
    print(f"║  Generated  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S'):<{width - 15}}║")
    print(f"{'╚' + bar + '╝'}")

    if total_matched == 0:
        print("\n  ✔  No CRITICAL or ERROR entries found.\n")
        return

    for sev in SEVERITY_ORDER:
        records = findings.get(sev, [])
        if not records:
            continue

        label = _c(sev, SEV_COLOUR.get(sev, ""))
        escalated_count = sum(1 for r in records if r.get("escalated"))
        print(f"\n  {label}  ({len(records)} occurrences"
              + (f", {escalated_count} escalated" if escalated_count else "") + ")")
        print("  " + "─" * (width - 2))

        # Group by file for readability
        by_file: dict[Path, list[dict]] = defaultdict(list)
        for rec in records:
            by_file[rec["file"]].append(rec)

        for fpath, frecs in by_file.items():
            print(f"\n  📄 {fpath}  [{len(frecs)} hit(s)]")
            for rec in frecs[:20]:      # cap per-file output to 20 lines
                ts   = f"  {rec['timestamp']}" if rec["timestamp"] else ""
                src  = f" [{rec['source']}]" if rec["source"] else ""
                esc  = " ⚡escalated" if rec.get("escalated") else ""
                alrt = ""
                if "alert_ok" in rec:
                    alrt = (" ✔alert" if rec["alert_ok"] else " ✘alert-failed")
                print(f"    L{rec['lineno']:>5}{ts}{src}{esc}{alrt}")
                print(f"           {rec['message'][:100]}")
            if len(frecs) > 20:
                print(f"           … and {len(frecs) - 20} more.")

    print(f"\n{'═' * width}\n")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    args = parse_args()

    log_dir: Path = args.log_dir.expanduser().resolve()
    if not log_dir.exists():
        print(f"[ERROR] Directory not found: {log_dir}", file=sys.stderr)
        return 2
    if not log_dir.is_dir():
        print(f"[ERROR] Not a directory: {log_dir}", file=sys.stderr)
        return 2

    findings: dict[str, list[dict]] = defaultdict(list)
    alert_count = [0]           # list so scan_file can mutate it
    files_scanned = 0
    total_matched = 0

    t_start = datetime.now()

    for logfile in iter_log_files(log_dir, recursive=args.recursive):
        files_scanned += 1
        n = scan_file(
            filepath=logfile,
            findings=findings,
            alert_count=alert_count,
            max_alerts=args.max_alerts,
            dry_run=args.dry_run,
        )
        total_matched += n

    elapsed = (datetime.now() - t_start).total_seconds()

    print_report(
        findings=findings,
        files_scanned=files_scanned,
        total_matched=total_matched,
        alert_count=alert_count[0],
        elapsed=elapsed,
        log_dir=log_dir,
    )

    # Exit 1 if any CRITICAL was found — useful in CI pipelines
    return 1 if findings.get("CRITICAL") else 0


if __name__ == "__main__":
    sys.exit(main())
