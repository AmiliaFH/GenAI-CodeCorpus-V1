import json
import sys


REQUIRED_KEYS = ["name", "version", "author", "dependencies"]


if len(sys.argv) != 2:
    print("Usage: python Practical_GC_Easy_S6_I2.py <json_file>")
    sys.exit(1)

json_file = sys.argv[1]

try:
    with open(json_file, "r", encoding="utf-8") as file:
        data = json.load(file)
except FileNotFoundError:
    print(f"Error: File not found: {json_file}")
    sys.exit(1)
except json.JSONDecodeError:
    print(f"Error: Invalid JSON in file: {json_file}")
    sys.exit(1)

if not isinstance(data, dict):
    print("Error: JSON root must be an object")
    sys.exit(1)

missing_keys = [key for key in REQUIRED_KEYS if key not in data]

if missing_keys:
    for key in missing_keys:
        print(f"Missing key: {key}")
else:
    print("Validation passed")
