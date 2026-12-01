import json
import sys


REQUIRED_KEYS = ["name", "version", "author", "dependencies"]


def main():
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <json_file>")
        sys.exit(1)

    json_file = sys.argv[1]

    try:
        with open(json_file, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        print(f"Error: File not found: {json_file}")
        sys.exit(1)
    except json.JSONDecodeError as error:
        print(f"Error: Invalid JSON: {error}")
        sys.exit(1)
    except OSError as error:
        print(f"Error: Could not read file: {error}")
        sys.exit(1)

    missing_keys = [key for key in REQUIRED_KEYS if key not in data]

    if missing_keys:
        for key in missing_keys:
            print(f"Error: Missing required key: {key}")
        sys.exit(1)

    print("Validation passed")
    print("Validated data:")
    print(json.dumps(data, indent=4))


if __name__ == "__main__":
    main()