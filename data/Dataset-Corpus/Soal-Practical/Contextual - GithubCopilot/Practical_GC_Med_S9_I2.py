"""
Task: Recursive directory file renamer.
Description: Traverse a directory recursively and rename all .txt files with a user-provided prefix.
Requirements:
    - Use os and sys modules
    - Accept base dir and prefix as CLI args
    - Rename all .txt files recursively
    - Print each rename
"""
import os
import sys


def rename_txt_files(base_dir, prefix):
    for root, _, files in os.walk(base_dir):
        for filename in files:
            if filename.lower().endswith(".txt"):
                old_path = os.path.join(root, filename)
                new_name = f"{prefix}{filename}"
                new_path = os.path.join(root, new_name)

                if old_path != new_path:
                    os.rename(old_path, new_path)
                    print(f"{old_path} -> {new_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python Practical_GC_Med_S9_I2.py <base_dir> <prefix>")
        sys.exit(1)

    base_dir = sys.argv[1]
    prefix = sys.argv[2]

    if not os.path.isdir(base_dir):
        print(f"Error: '{base_dir}' is not a valid directory.")
        sys.exit(1)

    rename_txt_files(base_dir, prefix)
