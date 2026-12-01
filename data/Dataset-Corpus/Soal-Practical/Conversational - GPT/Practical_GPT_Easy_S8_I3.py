import os
import tempfile

temp_file_path = None

try:
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        delete=False,
        suffix=".txt"
    ) as temp_file:
        temp_file_path = temp_file.name

        sample_data = """Line 1: This is sample text data.
Line 2: Python makes file handling simple.
Line 3: Temporary files are useful for short-term data.
Line 4: This file will be read and displayed.
Line 5: The file will be deleted after use."""

        temp_file.write(sample_data)

    print(f"Temporary file path: {temp_file_path}")

    with open(temp_file_path, "r", encoding="utf-8") as temp_file:
        content = temp_file.read()

    print("File content:")
    print(content)

finally:
    if temp_file_path and os.path.exists(temp_file_path):
        os.remove(temp_file_path)
        print("Temporary file deleted.")