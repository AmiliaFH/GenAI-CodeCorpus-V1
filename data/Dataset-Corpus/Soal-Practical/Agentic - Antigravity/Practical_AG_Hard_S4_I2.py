#!/usr/bin/env python3.11
"""
run_concurrent.py — Execute shell commands concurrently from a text file.

Usage:
    python3.11 run_concurrent.py <commands_file>

The commands file should contain one shell command per line.
Blank lines and lines starting with '#' are ignored.
"""

import subprocess
import sys
import threading
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CommandResult:
    command: str
    stdout: str = ""
    stderr: str = ""
    returncode: int | None = None
    error: str = ""  # populated if the thread itself raised an exception


def run_command(cmd: str, result: CommandResult) -> None:
    """Run a single shell command and store its output in *result*."""
    try:
        proc = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
        )
        result.stdout = proc.stdout
        result.stderr = proc.stderr
        result.returncode = proc.returncode
    except Exception as exc:  # noqa: BLE001
        result.error = str(exc)
        result.returncode = -1


def load_commands(path: Path) -> list[str]:
    """Read commands from *path*, skipping blanks and comments."""
    commands: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            commands.append(line)
    return commands


def print_result(result: CommandResult, index: int) -> None:
    """Pretty-print a single CommandResult."""
    sep = "─" * 60
    print(sep)
    print(f"[{index}] $ {result.command}")
    print(f"    Return code : {result.returncode}")

    if result.error:
        print(f"    Thread error: {result.error}")

    if result.stdout:
        print("    STDOUT:")
        for line in result.stdout.splitlines():
            print(f"        {line}")

    if result.stderr:
        print("    STDERR:")
        for line in result.stderr.splitlines():
            print(f"        {line}")


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <commands_file>", file=sys.stderr)
        return 2

    commands_path = Path(sys.argv[1])
    if not commands_path.is_file():
        print(f"Error: '{commands_path}' is not a file.", file=sys.stderr)
        return 1

    commands = load_commands(commands_path)
    if not commands:
        print("No commands found in file.", file=sys.stderr)
        return 1

    print(f"Running {len(commands)} command(s) concurrently…\n")

    # Build one result object per command, then spin up one thread per command.
    results: list[CommandResult] = [CommandResult(command=cmd) for cmd in commands]
    threads: list[threading.Thread] = [
        threading.Thread(target=run_command, args=(result.command, result), daemon=True)
        for result in results
    ]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    # Print results in original order.
    for index, result in enumerate(results, start=1):
        print_result(result, index)

    print("─" * 60)

    # Exit with a non-zero code if any command failed.
    failed = sum(1 for r in results if r.returncode != 0)
    if failed:
        print(f"\n{failed}/{len(results)} command(s) failed.")
        return 1

    print(f"\nAll {len(results)} command(s) completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
