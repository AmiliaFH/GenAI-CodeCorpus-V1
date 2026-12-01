#!/usr/bin/env python3
"""
parse_xml.py — Extract all <item> elements from an XML file.

Usage:
    python parse_xml.py <filename.xml>
"""

import sys
import xml.etree.ElementTree as ET


def parse_items(filepath: str) -> None:
    """Parse *filepath* and print every <item> element found."""
    try:
        tree = ET.parse(filepath)
    except FileNotFoundError:
        print(f"Error: file not found — '{filepath}'", file=sys.stderr)
        sys.exit(1)
    except ET.ParseError as exc:
        print(f"Error: malformed XML in '{filepath}' — {exc}", file=sys.stderr)
        sys.exit(2)

    root = tree.getroot()
    items = root.findall(".//item")   # search the whole tree, any depth
    total = len(items)

    if total == 0:
        print("No <item> elements found.")
        return

    print(f"Found {total} <item> element(s):\n")
    print("-" * 40)

    for index, item in enumerate(items, start=1):
        text = (item.text or "").strip()
        attrs = item.attrib                     # dict of all attributes

        print(f"Item {index}:")
        print(f"  Text      : {text if text else '(empty)'}")

        if attrs:
            for attr_name, attr_value in attrs.items():
                print(f"  Attribute : {attr_name} = {attr_value}")
        else:
            print("  Attributes: (none)")

        print("-" * 40)

    print(f"\nTotal items parsed: {total}")


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <filename.xml>", file=sys.stderr)
        sys.exit(1)

    parse_items(sys.argv[1])


if __name__ == "__main__":
    main()
