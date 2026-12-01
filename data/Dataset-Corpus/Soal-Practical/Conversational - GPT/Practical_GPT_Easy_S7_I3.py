#!/usr/bin/env python3

import argparse
import subprocess


def main():
    parser = argparse.ArgumentParser(
        description="Execute a shell command and display its output."
    )
    parser.add_argument(
        "command",
        help="Shell command to execute"
    )
    args = parser.parse_args()

    result = subprocess.run(
        args.command,
        shell=True,
        capture_output=True,
        text=True
    )

    print("STDOUT:")
    print(result.stdout)

    print("STDERR:")
    print(result.stderr)

    print(f"Return code: {result.returncode}")


if __name__ == "__main__":
    main()