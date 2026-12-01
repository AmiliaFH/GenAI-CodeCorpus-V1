"""
temp_file_demo.py
Python 3.11 – Creates a temporary file, writes sample data,
reads it back, prints its path, then guarantees cleanup.
"""

import tempfile
import os


SAMPLE_LINES = [
    "Line 1: The quick brown fox jumps over the lazy dog.",
    "Line 2: Python's tempfile module handles cross-platform temp I/O.",
    "Line 3: Always clean up resources, even when errors occur.",
    "Line 4: Context managers make safe resource handling effortless.",
    "Line 5: Temporary files are great for intermediate data processing.",
    "Line 6: This line confirms we wrote more than the minimum required.",
]


def main() -> None:
    # delete=False lets us control deletion manually so the path
    # stays valid between the write and read steps.
    tmp = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".txt",
        prefix="demo_",
        delete=False,
        encoding="utf-8",
    )

    try:
        print(f"Temp file created : {tmp.name}\n")

        # ── Write ──────────────────────────────────────────────────────
        with tmp:  # closes the file handle when the block exits
            for line in SAMPLE_LINES:
                tmp.write(line + "\n")

        # ── Read back ──────────────────────────────────────────────────
        print("─" * 55)
        print("File contents:")
        print("─" * 55)
        with open(tmp.name, encoding="utf-8") as fh:
            content = fh.read()
            print(content, end="")
        print("─" * 55)
        print(f"\nTotal lines read: {content.count(chr(10))}")

    finally:
        # Guaranteed cleanup – runs even if an exception was raised.
        if os.path.exists(tmp.name):
            os.remove(tmp.name)
            print(f"\nCleaned up      : {tmp.name} deleted ✓")
        else:
            print("\nNotice: temp file was already removed.")


if __name__ == "__main__":
    main()
