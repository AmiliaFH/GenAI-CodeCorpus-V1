#!/usr/bin/env python3.11
"""
parse_xml.py — Extract all <item> elements from an XML file.

Usage:
    python3.11 parse_xml.py <filename.xml>
"""

import sys
import xml.etree.ElementTree as ET


def parse_items(filepath: str) -> None:
    """Parse the XML file and print every <item> element found."""
    try:
        tree = ET.parse(filepath)
    except FileNotFoundError:
        print(f"Error: File not found — '{filepath}'", file=sys.stderr)
        sys.exit(1)
    except ET.ParseError as exc:
        print(f"Error: Malformed XML in '{filepath}' — {exc}", file=sys.stderr)
        sys.exit(2)

    root = tree.getroot()
    items = root.findall(".//item")  # search the entire tree
    total = len(items)

    if total == 0:
        print("No <item> elements found in the document.")
        return

    print(f"Found {total} <item> element(s):\n")

    for idx, item in enumerate(items, start=1):
        text = (item.text or "").strip()
        attrs = item.attrib  # dict of all attributes

        print(f"  Item {idx}:")
        print(f"    Text      : {text if text else '(empty)'}")

        if attrs:
            for attr_name, attr_value in attrs.items():
                print(f"    Attribute : {attr_name} = {attr_value}")
        else:
            print("    Attributes: (none)")

        print()

    print(f"Total items parsed: {total}")


def main() -> None:
    if len(sys.argv) != 2:
        script = sys.argv[0]
        print(f"Usage: python3.11 {script} <filename.xml>", file=sys.stderr)
        sys.exit(1)

    parse_items(sys.argv[1])


if __name__ == "__main__":
    main()
