#!/usr/bin/env python3

import argparse
import subprocess
import threading


def run_command(command, results, index):
    try:
        process = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True
        )

        results[index] = {
            "command": command,
            "stdout": process.stdout,
            "stderr": process.stderr,
            "returncode": process.returncode,
        }
    except Exception as exc:
        results[index] = {
            "command": command,
            "stdout": "",
            "stderr": str(exc),
            "returncode": -1,
        }


def main():
    parser = argparse.ArgumentParser(
        description="Run shell commands concurrently and collect their outputs."
    )
    parser.add_argument(
        "command_file",
        help="Path to a text file containing one shell command per line."
    )
    args = parser.parse_args()

    try:
        with open(args.command_file, "r", encoding="utf-8") as file:
            commands = [
                line.strip()
                for line in file
                if line.strip() and not line.lstrip().startswith("#")
            ]
    except OSError as exc:
        print(f"Error reading command file: {exc}")
        return 1

    if not commands:
        print("No commands found in the command file.")
        return 0

    results = [None] * len(commands)
    threads = []

    for index, command in enumerate(commands):
        thread = threading.Thread(
            target=run_command,
            args=(command, results, index)
        )
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    for result in results:
        print("=" * 70)
        print(f"Command: {result['command']}")
        print(f"Return code: {result['returncode']}")
        print("-" * 70)
        print("STDOUT:")
        print(result["stdout"], end="" if result["stdout"].endswith("\n") else "\n")
        print("-" * 70)
        print("STDERR:")
        print(result["stderr"], end="" if result["stderr"].endswith("\n") else "\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())