import os
import sys


def rename_txt_files(base_dir, prefix):
    """Recursively rename all .txt files in base_dir with the given prefix."""
    for root, _, files in os.walk(base_dir):
        for file_name in files:
            if not file_name.lower().endswith(".txt"):
                continue

            old_path = os.path.join(root, file_name)
            name, ext = os.path.splitext(file_name)
            new_name = f"{prefix}{name}{ext}"
            new_path = os.path.join(root, new_name)

            if old_path != new_path:
                os.rename(old_path, new_path)
                print(f"Renamed: {old_path} -> {new_path}")


def main():
    if len(sys.argv) != 3:
        print("Usage: python Practical_GC_Med_S9_I1.py <base_dir> <prefix>", file=sys.stderr)
        sys.exit(1)

    base_dir = sys.argv[1]
    prefix = sys.argv[2]

    if not os.path.isdir(base_dir):
        print(f"Error: directory not found: {base_dir}", file=sys.stderr)
        sys.exit(1)

    rename_txt_files(base_dir, prefix)


if __name__ == "__main__":
    main()
