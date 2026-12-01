"""
Run shell commands from a file concurrently and print each result.
"""
import subprocess
import sys
import threading


def run_command(command, results, index):
	"""Run one command and store its completed process result."""
	results[index] = subprocess.run(
		command,
		shell=True,
		capture_output=True,
		text=True,
	)


def main():
	if len(sys.argv) != 2:
		print(f"Usage: {sys.argv[0]} COMMAND_FILE", file=sys.stderr)
		return 1

	try:
		with open(sys.argv[1], encoding="utf-8") as command_file:
			commands = [line.strip() for line in command_file if line.strip()]
	except OSError as error:
		print(f"Could not read command file: {error}", file=sys.stderr)
		return 1

	results = [None] * len(commands)
	threads = [
		threading.Thread(target=run_command, args=(command, results, index))
		for index, command in enumerate(commands)
	]

	for thread in threads:
		thread.start()
	for thread in threads:
		thread.join()

	for command, result in zip(commands, results):
		print(f"Command: {command}")
		print(f"stdout: {result.stdout}", end="")
		print(f"stderr: {result.stderr}", end="")
		print(f"return code: {result.returncode}")

	return 0


if __name__ == "__main__":
	sys.exit(main())
