import tempfile
import os

temp_file_path = None

try:
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        delete=False
    ) as temp_file:
        temp_file_path = temp_file.name

        sample_data = (
            "Line 1: Hello, World!\n"
            "Line 2: This is sample data.\n"
            "Line 3: Python 3.11 is being used.\n"
            "Line 4: This file is temporary.\n"
            "Line 5: The data will be read and printed.\n"
        )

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