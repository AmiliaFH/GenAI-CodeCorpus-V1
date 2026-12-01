"""
Create a temporary file, write sample data, read it back, print content and path, then delete.
Uses the tempfile module and ensures cleanup even on error.
"""
import tempfile
import os


def main():
	temp_path = None
	try:
		# Create a named temporary file so we can reopen it by path
		with tempfile.NamedTemporaryFile(mode="w", delete=False, encoding="utf-8") as tf:
			temp_path = tf.name
			lines = [
				"Line 1: Sample data",
				"Line 2: More sample data",
				"Line 3: Even more data",
				"Line 4: Additional line",
				"Line 5: Final sample line",
			]
			for l in lines:
				tf.write(l + "\n")

		# Read the file back and print content and path
		with open(temp_path, "r", encoding="utf-8") as f:
			content = f.read()

		print("Temporary file path:", temp_path)
		print("Temporary file content:\n" + content)

	except Exception as exc:
		print("An error occurred:", exc)
		raise
	finally:
		# Ensure the temp file is removed even if an error occurs
		if temp_path and os.path.exists(temp_path):
			try:
				os.remove(temp_path)
				print("Temporary file deleted:", temp_path)
			except Exception as rm_exc:
				print("Failed to delete temporary file:", rm_exc)


if __name__ == "__main__":
	main()

