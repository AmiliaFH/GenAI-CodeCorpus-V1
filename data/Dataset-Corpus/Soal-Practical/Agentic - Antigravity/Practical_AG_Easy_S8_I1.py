"""
temp_file_demo.py
Python 3.11 — Creates a temporary file, writes sample data,
reads it back, prints it, and guarantees cleanup via try/finally.
"""

import tempfile
import os


SAMPLE_LINES = [
    "Line 1: The quick brown fox jumps over the lazy dog.",
    "Line 2: Python 3.11 introduced faster CPython and fine-grained error locations.",
    "Line 3: Temporary files are useful for intermediate data that shouldn't persist.",
    "Line 4: The tempfile module handles cross-platform temp-directory resolution.",
    "Line 5: Always clean up resources — even when exceptions occur.",
]


def main() -> None:
    # NamedTemporaryFile with delete=False so we control deletion timing.
    tmp = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".txt",
        prefix="demo_",
        delete=False,
        encoding="utf-8",
    )

    tmp_path = tmp.name
    print(f"[INFO] Temporary file created: {tmp_path}\n")

    try:
        # ── Write ────────────────────────────────────────────────────────────
        with tmp:                          # closes the file after writing
            for line in SAMPLE_LINES:
                tmp.write(line + "\n")
        print("[INFO] Data written successfully.")

        # ── Read back ────────────────────────────────────────────────────────
        print("\n[INFO] Reading content back from temp file:")
        print("─" * 60)
        with open(tmp_path, "r", encoding="utf-8") as fh:
            content = fh.read()
        print(content, end="")
        print("─" * 60)

        # ── Simulate optional processing ─────────────────────────────────────
        line_count = content.count("\n")
        print(f"\n[INFO] Total lines written: {line_count}")

    finally:
        # ── Cleanup — runs even if an exception is raised above ──────────────
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
            print(f"\n[INFO] Temporary file deleted: {tmp_path}")
        else:
            print(f"\n[WARN] File already gone: {tmp_path}")


if __name__ == "__main__":
    main()
