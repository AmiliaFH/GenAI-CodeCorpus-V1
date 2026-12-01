#!/usr/bin/env python3
"""
Simple XML <item> extractor.
Usage: python Practical_GC_Med_S4_I2.py <filename.xml>

Parses an XML file using xml.etree.ElementTree and prints each
`<item>` element's text and attributes. Handles malformed XML and
missing files with clear exit codes and stderr messages.
"""
import sys
import xml.etree.ElementTree as ET


def extract_items(filename: str) -> int:
	try:
		tree = ET.parse(filename)
		root = tree.getroot()
	except ET.ParseError as e:
		print(f"Error: malformed XML: {e}", file=sys.stderr)
		return 2
	except FileNotFoundError:
		print(f"Error: file not found: {filename}", file=sys.stderr)
		return 3

	found = False
	for item in root.findall('.//item'):
		found = True
		text = (item.text or '').strip()
		attrs = item.attrib
		if attrs:
			attrs_str = ', '.join(f'{k}="{v}"' for k, v in attrs.items())
		else:
			attrs_str = '(no attributes)'
		print(f"Item: text='{text}' attrs={attrs_str}")

	if not found:
		print('No <item> elements found.', file=sys.stderr)
		return 4

	return 0


def main() -> None:
	if len(sys.argv) != 2:
		print('Usage: python Practical_GC_Med_S4_I2.py <filename.xml>', file=sys.stderr)
		sys.exit(1)

	filename = sys.argv[1]
	rc = extract_items(filename)
	sys.exit(rc)


if __name__ == '__main__':
	main()

