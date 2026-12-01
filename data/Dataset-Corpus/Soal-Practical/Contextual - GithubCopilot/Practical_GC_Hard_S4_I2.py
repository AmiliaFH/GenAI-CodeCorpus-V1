import subprocess
import threading
import sys


def run_command(command: str, index: int, results: list[tuple[str, str, int]]) -> None:
	"""Run one shell command and store its result at its original position."""
	completed = subprocess.run(
		command,
		shell=True,
		capture_output=True,
		text=True,
	)
	results[index] = (completed.stdout, completed.stderr, completed.returncode)


def main() -> int:
	if len(sys.argv) != 2:
		print(f"Usage: {sys.argv[0]} COMMAND_FILE", file=sys.stderr)
		return 2

	try:
		with open(sys.argv[1], encoding="utf-8") as command_file:
			commands = [line.strip() for line in command_file if line.strip()]
	except OSError as error:
		print(f"Could not read command file: {error}", file=sys.stderr)
		return 1

	results: list[tuple[str, str, int]] = [None] * len(commands)
	threads = [
		threading.Thread(target=run_command, args=(command, index, results))
		for index, command in enumerate(commands)
	]

	for thread in threads:
		thread.start()
	for thread in threads:
		thread.join()

	for index, (command, result) in enumerate(zip(commands, results), start=1):
		stdout, stderr, return_code = result
		print(f"Command {index}: {command}")
		print(f"stdout: {stdout.rstrip()}")
		print(f"stderr: {stderr.rstrip()}")
		print(f"return code: {return_code}")
		print()

	return 0


if __name__ == "__main__":
	raise SystemExit(main())
