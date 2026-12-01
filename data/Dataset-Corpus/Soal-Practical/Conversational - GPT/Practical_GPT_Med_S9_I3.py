import os
import sys

def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <base_directory> <prefix>")
        sys.exit(1)

    base_directory = sys.argv[1]
    prefix = sys.argv[2]

    if not os.path.isdir(base_directory):
        print(f"Error: Directory does not exist: {base_directory}")
        sys.exit(1)

    for root, _, files in os.walk(base_directory):
        for filename in files:
            if filename.lower().endswith(".txt"):
                old_path = os.path.join(root, filename)
                new_filename = prefix + filename
                new_path = os.path.join(root, new_filename)

                if old_path == new_path:
                    continue

                os.rename(old_path, new_path)
                print(f"Renamed: {old_path} -> {new_path}")


if __name__ == "__main__":
    main()