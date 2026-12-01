#!/usr/bin/env python3.11
"""
validate_json.py — Parses a JSON file and validates required keys.

Usage:
    python3.11 validate_json.py <path/to/file.json>
"""

import sys
import json

REQUIRED_KEYS = ["name", "version", "author", "dependencies"]


def load_json(file_path: str) -> dict:
    """Read and parse a JSON file, with clear error handling."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File not found — '{file_path}'")
        sys.exit(1)
    except PermissionError:
        print(f"Error: Permission denied — cannot read '{file_path}'")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in '{file_path}' — {e}")
        sys.exit(1)


def validate_keys(data: dict) -> bool:
    """Check for required keys and print a specific error for each missing one."""
    if not isinstance(data, dict):
        print("Error: JSON root must be an object (got a non-object type).")
        sys.exit(1)

    missing = [key for key in REQUIRED_KEYS if key not in data]

    for key in missing:
        print(f"Missing required key: '{key}'")

    return len(missing) == 0


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3.11 validate_json.py <path/to/file.json>")
        sys.exit(1)

    file_path = sys.argv[1]
    data = load_json(file_path)

    if validate_keys(data):
        print("Validation passed")
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
