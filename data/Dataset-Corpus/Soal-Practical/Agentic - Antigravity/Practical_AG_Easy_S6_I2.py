#!/usr/bin/env python3.11
"""
validate_json.py — Parses a JSON file and validates required keys.

Usage:
    python3.11 validate_json.py <path/to/file.json>
"""

import json
import sys
from pathlib import Path

REQUIRED_KEYS = ["name", "version", "author", "dependencies"]


def load_json(file_path: str) -> dict:
    path = Path(file_path)

    if not path.exists():
        print(f"Error: File not found: '{file_path}'")
        sys.exit(1)

    if not path.is_file():
        print(f"Error: Path is not a file: '{file_path}'")
        sys.exit(1)

    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON — {e}")
        sys.exit(1)
    except OSError as e:
        print(f"Error: Could not read file — {e}")
        sys.exit(1)


def validate_keys(data: dict) -> list[str]:
    """Return a list of missing required keys."""
    if not isinstance(data, dict):
        print("Error: JSON root must be an object (got a non-dict type).")
        sys.exit(1)

    return [key for key in REQUIRED_KEYS if key not in data]


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3.11 validate_json.py <path/to/file.json>")
        sys.exit(1)

    file_path = sys.argv[1]
    data = load_json(file_path)
    missing = validate_keys(data)

    if missing:
        for key in missing:
            print(f"Missing required key: '{key}'")
        sys.exit(1)
    else:
        print("Validation passed")


if __name__ == "__main__":
    main()
