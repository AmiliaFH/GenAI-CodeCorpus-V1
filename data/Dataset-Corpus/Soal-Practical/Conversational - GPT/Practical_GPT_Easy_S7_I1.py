#!/usr/bin/env python3

import subprocess
import sys


def main():
    if len(sys.argv) < 2:
        print("Usage: python script.py <shell command>")
        sys.exit(1)

    command = " ".join(sys.argv[1:])

    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True
    )

    print("STDOUT:")
    print(result.stdout)

    print("STDERR:")
    print(result.stderr)

    print("Return code:")
    print(result.returncode)


if __name__ == "__main__":
    main()