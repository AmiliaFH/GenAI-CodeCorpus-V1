#!/usr/bin/env python3

import sys
import xml.etree.ElementTree as ET


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <xml_file>")
        sys.exit(1)

    filename = sys.argv[1]

    try:
        tree = ET.parse(filename)
        root = tree.getroot()
    except ET.ParseError as e:
        print(f"Error: Malformed XML file: {e}", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(f"Error: Cannot read XML file: {e}", file=sys.stderr)
        sys.exit(1)

    items = root.iter("item")

    count = 0
    for item in items:
        count += 1
        text = item.text.strip() if item.text else ""
        print(f"Item {count}:")
        print(f"  Text: {text}")
        print(f"  Attributes: {item.attrib}")

    print(f"Total items found: {count}")


if __name__ == "__main__":
    main()