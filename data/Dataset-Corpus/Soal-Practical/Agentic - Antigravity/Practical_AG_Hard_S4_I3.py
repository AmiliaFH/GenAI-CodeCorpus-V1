#!/usr/bin/env python3.11
"""
run_concurrent.py — Execute shell commands from a file concurrently.

Usage:
    python3.11 run_concurrent.py <commands_file.txt>
"""

import subprocess
import sys
import threading
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CommandResult:
    command: str
    stdout: str
    stderr: str
    returncode: int


def run_command(command: str, results: list[CommandResult], index: int, lock: threading.Lock) -> None:
    """Run a single shell command and store its result."""
    proc = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
    )
    result = CommandResult(
        command=command,
        stdout=proc.stdout,
        stderr=proc.stderr,
        returncode=proc.returncode,
    )
    with lock:
        results[index] = result


def load_commands(filepath: str) -> list[str]:
    """Read non-empty, non-comment lines from the commands file."""
    path = Path(filepath)
    if not path.is_file():
        print(f"Error: file not found: {filepath}", file=sys.stderr)
        sys.exit(1)

    commands = [
        line.strip()
        for line in path.read_text().splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]

    if not commands:
        print("Error: no commands found in file.", file=sys.stderr)
        sys.exit(1)

    return commands


def print_results(results: list[CommandResult]) -> None:
    """Print all results in original order with clear formatting."""
    separator = "─" * 60

    for i, result in enumerate(results, start=1):
        print(f"\n{separator}")
        print(f"[{i}] Command : {result.command}")
        print(f"    Exit code: {result.returncode}")

        if result.stdout:
            print("    STDOUT:")
            for line in result.stdout.splitlines():
                print(f"      {line}")

        if result.stderr:
            print("    STDERR:")
            for line in result.stderr.splitlines():
                print(f"      {line}")

    print(f"\n{separator}")
    failures = [r for r in results if r.returncode != 0]
    print(f"Done — {len(results)} command(s) run, {len(failures)} failure(s).")


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <commands_file.txt>", file=sys.stderr)
        sys.exit(1)

    commands = load_commands(sys.argv[1])
    print(f"Launching {len(commands)} command(s) concurrently...\n")

    results: list[CommandResult | None] = [None] * len(commands)
    lock = threading.Lock()

    threads = [
        threading.Thread(target=run_command, args=(cmd, results, i, lock))
        for i, cmd in enumerate(commands)
    ]

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print_results(results)  # type: ignore[arg-type]


if __name__ == "__main__":
    main()
