"""
temp_file_demo.py
Python 3.11 — Creates a temporary file, writes sample data,
reads it back, prints the content, then cleans up on exit.
"""

import tempfile
import os

SAMPLE_LINES = [
    "Line 1: The quick brown fox jumps over the lazy dog.",
    "Line 2: Python's tempfile module handles secure temp I/O.",
    "Line 3: Always clean up resources, even when errors occur.",
    "Line 4: Context managers make resource management painless.",
    "Line 5: This file will be deleted before the script exits.",
    "Line 6: Temporary files are great for intermediate data.",
    "Line 7: End of sample data.",
]


def main() -> None:
    # delete=False so we control deletion ourselves inside the finally block,
    # which guarantees cleanup even if an exception is raised mid-execution.
    tmp = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".txt",
        prefix="demo_",
        delete=False,
        encoding="utf-8",
    )

    try:
        # ── Write ──────────────────────────────────────────────────────────
        print(f"📄 Temp file created : {tmp.name}\n")

        for line in SAMPLE_LINES:
            tmp.write(line + "\n")

        tmp.flush()   # push buffered data to the OS
        tmp.close()   # close so we can re-open for reading

        # ── Read back ─────────────────────────────────────────────────────
        print("── File contents ────────────────────────────────────────")
        with open(tmp.name, encoding="utf-8") as fh:
            for lineno, text in enumerate(fh, start=1):
                print(f"  {lineno:>2}: {text}", end="")
        print("\n─────────────────────────────────────────────────────────\n")

        # Simulate potential processing here …
        print("✅ Data processed successfully.")

    except Exception as exc:
        print(f"❌ An error occurred: {exc}")
        raise

    finally:
        # Guaranteed cleanup — runs whether or not an exception was raised.
        if os.path.exists(tmp.name):
            os.remove(tmp.name)
            print(f"🗑️  Temp file deleted  : {tmp.name}")
        else:
            print("ℹ️  Temp file was already gone.")


if __name__ == "__main__":
    main()
