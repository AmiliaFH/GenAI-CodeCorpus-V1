import tempfile
import os

sample_data = """Line 1: Hello, World!
Line 2: This is sample data.
Line 3: Python 3.11 is being used.
Line 4: This file is temporary.
Line 5: The file will be deleted after reading.
"""

temp_file_path = None

try:
    with tempfile.NamedTemporaryFile(
        mode="w",
        delete=False,
        encoding="utf-8"
    ) as temp_file:
        temp_file_path = temp_file.name
        temp_file.write(sample_data)

    print(f"Temporary file path: {temp_file_path}")

    with open(temp_file_path, "r", encoding="utf-8") as temp_file:
        content = temp_file.read()

    print("File content:")
    print(content)

finally:
    if temp_file_path and os.path.exists(temp_file_path):
        os.remove(temp_file_path)