#!/usr/bin/env python3.11
"""
run_command.py — Execute a shell command and capture its output.

Usage:
    python run_command.py "<shell command>"

Example:
    python run_command.py "ls -la /tmp"
    python run_command.py "echo hello && echo world"
"""

import subprocess
import sys


def run_command(command: str) -> int:
    """
    Execute a shell command and print its stdout, stderr, and return code.

    Args:
        command: The shell command string to execute.

    Returns:
        The process return code.
    """
    print(f"Running: {command}\n{'-' * 40}")

    result = subprocess.run(
        command,
        shell=True,
        text=True,
        capture_output=True,
    )

    print("STDOUT:")
    print(result.stdout if result.stdout else "(empty)")

    print("\nSTDERR:")
    print(result.stderr if result.stderr else "(empty)")

    print(f"\nReturn code: {result.returncode}")

    return result.returncode


def main() -> None:
    if len(sys.argv) < 2:
        print("Error: no command provided.", file=sys.stderr)
        print(f"Usage: {sys.argv[0]} \"<shell command>\"", file=sys.stderr)
        sys.exit(1)

    # Join all arguments in case the user forgot quotes
    command = " ".join(sys.argv[1:])
    sys.exit(run_command(command))


if __name__ == "__main__":
    main()
