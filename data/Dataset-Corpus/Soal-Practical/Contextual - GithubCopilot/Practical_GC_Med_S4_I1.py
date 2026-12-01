"""
Task: XML file parser and node extractor.
Description: Parse an XML file and extract all <item> elements, printing their text and attributes.
Requirements:
	- Use xml.etree.ElementTree
	- Accept filename as CLI arg
	- Print text and attributes of each <item>
	- Handle malformed XML
"""

import argparse
import sys
import xml.etree.ElementTree as ET


def parse_items(filename: str) -> int:
	try:
		tree = ET.parse(filename)
		root = tree.getroot()
	except ET.ParseError as e:
		print(f"Error: Failed to parse XML file '{filename}': {e}", file=sys.stderr)
		return 2
	except FileNotFoundError:
		print(f"Error: File not found: '{filename}'", file=sys.stderr)
		return 2

	items = root.findall('.//item')
	if not items:
		print("No <item> elements found.")
		return 0

	for idx, item in enumerate(items, start=1):
		text = (item.text or '').strip()
		attrs = item.attrib
		print(f"Item {idx}:")
		print(f"  Text: {text}")
		print(f"  Attributes: {attrs if attrs else {}}")

	return 0


def main() -> None:
	parser = argparse.ArgumentParser(description='Extract <item> elements from an XML file.')
	parser.add_argument('filename', help='Path to the XML file')
	args = parser.parse_args()

	rc = parse_items(args.filename)
	sys.exit(rc)


if __name__ == '__main__':
	main()

