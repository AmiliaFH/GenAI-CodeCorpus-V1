import xml.etree.ElementTree as ET
import sys


def parse_xml_and_extract_items(filename):
    """Parse XML file and extract all <item> elements with their text and attributes."""
    try:
        # Parse the XML file
        tree = ET.parse(filename)
        root = tree.getroot()
        
        # Find all <item> elements
        items = root.findall('.//item')
        
        if not items:
            print(f"No <item> elements found in {filename}")
            return
        
        print(f"Found {len(items)} item(s):\n")
        
        # Process each item
        for idx, item in enumerate(items, 1):
            print(f"Item {idx}:")
            
            # Print text content
            text = item.text.strip() if item.text else "(no text)"
            print(f"  Text: {text}")
            
            # Print attributes
            if item.attrib:
                print(f"  Attributes:")
                for key, value in item.attrib.items():
                    print(f"    {key}: {value}")
            else:
                print(f"  Attributes: (none)")
            
            print()
    
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        sys.exit(1)
    except ET.ParseError as e:
        print(f"Error: Malformed XML in '{filename}'")
        print(f"  {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Check if filename argument is provided
    if len(sys.argv) < 2:
        print("Usage: python script.py <filename>")
        sys.exit(1)
    
    filename = sys.argv[1]
    parse_xml_and_extract_items(filename)
