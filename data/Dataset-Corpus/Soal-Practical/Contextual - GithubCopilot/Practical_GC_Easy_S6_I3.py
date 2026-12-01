import json
import sys

REQUIRED_KEYS = ["name", "version", "author", "dependencies"]


def main():
    if len(sys.argv) != 2:
        print("Usage: python Practical_GC_Easy_S6_I3.py <json_file>")
        sys.exit(1)

    file_path = sys.argv[1]

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        print(f"Error: File not found: {file_path}")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON file: {file_path}")
        sys.exit(1)

    if not isinstance(data, dict):
        print("Error: JSON root must be an object")
        sys.exit(1)

    missing_keys = [key for key in REQUIRED_KEYS if key not in data]

    if missing_keys:
        for key in missing_keys:
            print(f"Error: Missing key: {key}")
        sys.exit(1)

    print("Validation passed")


if __name__ == "__main__":
    main()
