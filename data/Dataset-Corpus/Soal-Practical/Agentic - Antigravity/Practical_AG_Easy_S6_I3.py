#!/usr/bin/env python3.11
"""
validate_json.py — Parses a JSON file and validates the presence of required keys.

Usage:
    python3 validate_json.py <path/to/file.json>
"""

import sys
import json


REQUIRED_KEYS = ["name", "version", "author", "dependencies"]


def load_json(file_path: str) -> dict:
    """Read and parse a JSON file, exiting with a clear message on failure."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"Error: File not found — '{file_path}'")
    except PermissionError:
        sys.exit(f"Error: Permission denied reading '{file_path}'")
    except json.JSONDecodeError as exc:
        sys.exit(f"Error: Invalid JSON in '{file_path}' — {exc}")


def validate(data: dict) -> list[str]:
    """Return a list of error messages for each missing required key."""
    return [
        f"Missing required key: '{key}'"
        for key in REQUIRED_KEYS
        if key not in data
    ]


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(f"Usage: {sys.argv[0]} <path/to/file.json>")

    file_path = sys.argv[1]
    data = load_json(file_path)

    if not isinstance(data, dict):
        sys.exit(
            f"Error: Expected a JSON object at the top level, "
            f"got {type(data).__name__!r} instead."
        )

    errors = validate(data)

    if errors:
        for error in errors:
            print(error)
        sys.exit(1)          # non-zero exit so CI/shell scripts can detect failure

    print("Validation passed")


if __name__ == "__main__":
    main()
