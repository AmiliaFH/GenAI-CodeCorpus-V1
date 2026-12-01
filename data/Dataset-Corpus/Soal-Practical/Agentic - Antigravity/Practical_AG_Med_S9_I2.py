#!/usr/bin/env python3
"""
rename_txt_files.py

Recursively traverses a directory and renames all .txt files
by prepending a user-supplied prefix to each filename.

Usage:
    python rename_txt_files.py <base_directory> <prefix>

Example:
    python rename_txt_files.py ./documents archive_
"""

import os
import sys


def rename_txt_files(base_dir: str, prefix: str) -> None:
    """
    Walk base_dir recursively and rename every .txt file found
    by prepending prefix to its filename.

    Args:
        base_dir: Root directory to start the traversal from.
        prefix:   String to prepend to each .txt filename.
    """
    if not os.path.isdir(base_dir):
        print(f"Error: '{base_dir}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    renamed_count = 0

    for dirpath, _dirnames, filenames in os.walk(base_dir):
        for filename in filenames:
            if not filename.lower().endswith(".txt"):
                continue

            # Skip files that already carry the prefix to avoid double-renaming
            # on repeated runs.
            if filename.startswith(prefix):
                print(f"Skipped (already prefixed): {os.path.join(dirpath, filename)}")
                continue

            old_path = os.path.join(dirpath, filename)
            new_filename = prefix + filename
            new_path = os.path.join(dirpath, new_filename)

            try:
                os.rename(old_path, new_path)
                print(f"Renamed: {old_path!r}  ->  {new_path!r}")
                renamed_count += 1
            except OSError as exc:
                print(f"Error renaming '{old_path}': {exc}", file=sys.stderr)

    print(f"\nDone. {renamed_count} file(s) renamed.")


def main() -> None:
    if len(sys.argv) != 3:
        print(
            "Usage: python rename_txt_files.py <base_directory> <prefix>",
            file=sys.stderr,
        )
        sys.exit(1)

    base_dir = sys.argv[1]
    prefix = sys.argv[2]

    rename_txt_files(base_dir, prefix)


if __name__ == "__main__":
    main()
