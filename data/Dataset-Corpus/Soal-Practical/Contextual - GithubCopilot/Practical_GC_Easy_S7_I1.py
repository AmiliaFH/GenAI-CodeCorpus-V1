#!/usr/bin/env python3
"""
Shell command executor with output capture.
Usage:
	python Practical_GC_Easy_S7_I1.py "<command>"
Examples:
	python Practical_GC_Easy_S7_I1.py "echo hello"
"""
import subprocess
import sys


def main():
	if len(sys.argv) < 2:
		print("Usage: python Practical_GC_Easy_S7_I1.py \"<command>\"")
		sys.exit(2)
	# Join all args to form the shell command
	cmd = " ".join(sys.argv[1:])
	result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
	# Print outputs separately
	print("STDOUT:")
	print(result.stdout, end="")
	print("STDERR:")
	print(result.stderr, end="")
	print("RETURN CODE:")
	print(result.returncode)


if __name__ == "__main__":
	main()
