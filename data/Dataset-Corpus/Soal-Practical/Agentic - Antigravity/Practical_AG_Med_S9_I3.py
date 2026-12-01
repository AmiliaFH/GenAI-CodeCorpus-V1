#!/usr/bin/env python3
"""
rename_files.py — Recursively prepend a prefix to all .txt files in a directory.

Usage:
    python rename_files.py <base_directory> <prefix>

Example:
    python rename_files.py ./docs draft_
"""

import os
import sys


def rename_txt_files(base_dir: str, prefix: str) -> None:
    """Walk *base_dir* recursively and rename every .txt file by prepending *prefix*."""
    if not os.path.isdir(base_dir):
        print(f"Error: '{base_dir}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    renamed_count = 0

    for dirpath, _dirnames, filenames in os.walk(base_dir):
        for filename in filenames:
            if not filename.lower().endswith(".txt"):
                continue

            # Skip files that already carry the prefix to avoid double-renaming
            if filename.startswith(prefix):
                print(f"[SKIP]   {os.path.join(dirpath, filename)}  (prefix already present)")
                continue

            old_path = os.path.join(dirpath, filename)
            new_name = prefix + filename
            new_path = os.path.join(dirpath, new_name)

            os.rename(old_path, new_path)
            print(f"[RENAME] {old_path}  →  {new_path}")
            renamed_count += 1

    print(f"\nDone. {renamed_count} file(s) renamed.")


def main() -> None:
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    base_dir = sys.argv[1]
    prefix   = sys.argv[2]

    rename_txt_files(base_dir, prefix)


if __name__ == "__main__":
    main()
