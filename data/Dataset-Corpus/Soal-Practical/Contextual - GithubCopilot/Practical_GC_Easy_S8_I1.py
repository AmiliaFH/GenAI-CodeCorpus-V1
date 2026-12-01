"""Task: Temporary file writer and cleanup.
Description: Create a temp file, write sample data, read it back, print content and path, then delete.
Requirements:
	- Use tempfile module
	- Write at least 5 lines
	- Delete file even on error
"""

import tempfile
import os
import sys


def main():
	sample_lines = [
		"Line 1: The quick brown fox",
		"Line 2: jumps over the lazy dog",
		"Line 3: Pack my box with five dozen liquor jugs",
		"Line 4: Sphinx of black quartz, judge my vow",
		"Line 5: How vexingly quick daft zebras jump",
	]

	tmp_path = None
	try:
		# Create a named temp file so we can re-open it by path
		with tempfile.NamedTemporaryFile(mode="w", delete=False, encoding="utf-8") as tf:
			tmp_path = tf.name
			for line in sample_lines:
				tf.write(line + "\n")

		# Read the file back and print its contents and path
		with open(tmp_path, "r", encoding="utf-8") as rf:
			content = rf.read()

		print("Temp file path:", tmp_path)
		print("Content:\n" + content)

	except Exception as exc:
		print("Error during temp-file operations:", exc, file=sys.stderr)
		raise

	finally:
		# Ensure deletion even if an error occurred
		if tmp_path is not None:
			try:
				if os.path.exists(tmp_path):
					os.remove(tmp_path)
					print("Deleted temp file:", tmp_path)
			except Exception as cleanup_exc:
				print("Failed to delete temp file:", tmp_path, "-", cleanup_exc, file=sys.stderr)


if __name__ == "__main__":
	main()
