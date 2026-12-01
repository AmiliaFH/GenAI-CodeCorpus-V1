import tempfile
import os
import sys


def write_read_delete():
	tmp_path = None
	try:
		lines = [
			"This is line 1\n",
			"This is line 2\n",
			"This is line 3\n",
			"This is line 4\n",
			"This is line 5\n",
		]
		# Create a named temporary file so we can show its path and keep it after closing
		with tempfile.NamedTemporaryFile(mode='w+', delete=False, encoding='utf-8', newline='') as tf:
			tmp_path = tf.name
			tf.writelines(lines)
			tf.flush()

		# Read back the file contents
		with open(tmp_path, 'r', encoding='utf-8') as f:
			content = f.read()

		print(f"Temp file path: {tmp_path}")
		print("Contents:")
		print(content)

	except Exception as e:
		print("Error during temp file operations:", e, file=sys.stderr)
		raise

	finally:
		# Ensure the file is deleted even if an error occurred
		if tmp_path and os.path.exists(tmp_path):
			try:
				os.remove(tmp_path)
				print(f"Deleted temp file: {tmp_path}")
			except Exception as e:
				print(f"Failed to delete temp file {tmp_path}: {e}", file=sys.stderr)


if __name__ == '__main__':
	write_read_delete()

