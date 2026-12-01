"""
Shell command executor with output capture.

Usage:
	python Practical_GC_Easy_S7_I3.py <command parts...>

The script runs the provided command via the shell (shell=True)
and prints stdout, stderr, and the return code separately.
"""

import subprocess
import sys


def run_shell_command(cmd: str) -> subprocess.CompletedProcess:
	return subprocess.run(
		cmd,
		shell=True,
		stdout=subprocess.PIPE,
		stderr=subprocess.PIPE,
		text=True,
	)


def main(argv: list[str] | None = None) -> int:
	if argv is None:
		argv = sys.argv

	if len(argv) < 2:
		print("Usage: python Practical_GC_Easy_S7_I3.py <command parts...>")
		return 2

	# Join all CLI args into a single shell command string so the user
	# can provide command parts without quoting the whole command.
	cmd = " ".join(argv[1:])

	result = run_shell_command(cmd)

	print("STDOUT:")
	print(result.stdout, end="")
	print("STDERR:")
	print(result.stderr, end="")
	print("RETURN CODE:", result.returncode)

	return result.returncode


if __name__ == "__main__":
	exit(main())
