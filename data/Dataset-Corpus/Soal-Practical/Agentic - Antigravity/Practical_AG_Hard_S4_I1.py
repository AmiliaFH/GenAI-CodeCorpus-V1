#!/usr/bin/env python3.11
"""
run_concurrent.py — Execute shell commands concurrently from a text file.

Usage:
    python3.11 run_concurrent.py <commands_file>

Each line in the file is treated as a shell command. Blank lines and lines
starting with '#' are ignored. All commands run in parallel; results are
printed together once every command has finished.
"""

import subprocess
import sys
import threading
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CommandResult:
    command: str
    returncode: int
    stdout: str
    stderr: str


def run_command(command: str, results: list[CommandResult], index: int) -> None:
    """Run a single shell command and store its result at the given index."""
    proc = subprocess.run(
        command,
        shell=True,
        text=True,
        capture_output=True,
    )
    results[index] = CommandResult(
        command=command,
        returncode=proc.returncode,
        stdout=proc.stdout,
        stderr=proc.stderr,
    )


def load_commands(filepath: Path) -> list[str]:
    """Read non-empty, non-comment lines from a file."""
    commands = []
    for raw in filepath.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            commands.append(line)
    return commands


def print_result(result: CommandResult, number: int, total: int) -> None:
    width = 72
    status = "OK" if result.returncode == 0 else f"FAILED (rc={result.returncode})"
    print("=" * width)
    print(f"[{number}/{total}] {result.command}")
    print(f"Status : {status}")

    if result.stdout:
        print("─── stdout " + "─" * (width - 11))
        print(result.stdout.rstrip())

    if result.stderr:
        print("─── stderr " + "─" * (width - 11))
        print(result.stderr.rstrip())

    if not result.stdout and not result.stderr:
        print("(no output)")

    print()


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <commands_file>", file=sys.stderr)
        return 2

    commands_file = Path(sys.argv[1])
    if not commands_file.is_file():
        print(f"Error: '{commands_file}' is not a file or does not exist.", file=sys.stderr)
        return 2

    commands = load_commands(commands_file)
    if not commands:
        print("No commands found in file.", file=sys.stderr)
        return 0

    total = len(commands)
    print(f"Running {total} command(s) concurrently…\n")

    # Pre-allocate results list so threads can write by index without a lock.
    results: list[CommandResult | None] = [None] * total

    threads = [
        threading.Thread(target=run_command, args=(cmd, results, i), daemon=True)
        for i, cmd in enumerate(commands)
    ]

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Print results in original order.
    overall_rc = 0
    for i, result in enumerate(results):
        assert result is not None  # every thread wrote its slot
        print_result(result, i + 1, total)
        if result.returncode != 0:
            overall_rc = 1

    failed = sum(1 for r in results if r.returncode != 0)  # type: ignore[union-attr]
    print("=" * 72)
    print(f"Done. {total - failed}/{total} command(s) succeeded.")

    return overall_rc


if __name__ == "__main__":
    sys.exit(main())
