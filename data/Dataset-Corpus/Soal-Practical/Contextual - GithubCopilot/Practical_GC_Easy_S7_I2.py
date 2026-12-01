"""
Task: Shell command executor with output capture.
Description: Accept a shell command as CLI argument, execute it with subprocess, and print stdout, stderr, and return code.

Usage:
	python Practical_GC_Easy_S7_I2.py "ls -la"

Requirements satisfied:
	- Uses `subprocess` module
	- Uses `shell=True`
	- Prints stdout, stderr, and return code separately
"""
import subprocess
import sys


def main() -> None:
	if len(sys.argv) < 2:
		print("Usage: python Practical_GC_Easy_S7_I2.py '<shell command>'")
		sys.exit(2)

	# Join all CLI args into a single shell command string.
	cmd = " ".join(sys.argv[1:])

	try:
		result = subprocess.run(
			cmd,
			shell=True,
			capture_output=True,
			text=True,
		)
	except Exception as exc:
		print("Execution failed:", exc, file=sys.stderr)
		sys.exit(1)

	# Print outputs clearly and separately.
	print("STDOUT:")
	if result.stdout:
		print(result.stdout, end="")

	print("STDERR:")
	if result.stderr:
		print(result.stderr, end="")

	print("Return code:", result.returncode)

	# Exit with the same return code as the executed command.
	sys.exit(result.returncode)


if __name__ == "__main__":
	main()

