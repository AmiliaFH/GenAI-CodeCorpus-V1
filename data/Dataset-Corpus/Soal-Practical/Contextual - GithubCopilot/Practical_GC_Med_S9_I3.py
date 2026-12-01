import os
import sys


def rename_txt_files(base_dir, prefix):
    """Rename all .txt files in the directory tree with the given prefix."""
    for root, _, files in os.walk(base_dir):
        for filename in files:
            if filename.lower().endswith(".txt"):
                old_path = os.path.join(root, filename)
                name_without_ext, ext = os.path.splitext(filename)
                new_name = f"{prefix}{name_without_ext}{ext}"
                new_path = os.path.join(root, new_name)

                if old_path != new_path:
                    os.rename(old_path, new_path)
                    print(f"Renamed: {old_path} -> {new_path}")


def main():
    if len(sys.argv) != 3:
        print("Usage: python Practical_GC_Med_S9_I3.py <base_dir> <prefix>")
        sys.exit(1)

    base_dir = sys.argv[1]
    prefix = sys.argv[2]

    if not os.path.isdir(base_dir):
        print(f"Error: directory not found: {base_dir}")
        sys.exit(1)

    rename_txt_files(base_dir, prefix)


if __name__ == "__main__":
    main()
