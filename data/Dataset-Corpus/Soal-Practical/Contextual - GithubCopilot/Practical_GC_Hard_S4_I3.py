import subprocess
import sys
import threading


def run_command(command: str) -> tuple[str, str, int]:
	completed = subprocess.run(
		command,
		shell=True,
		capture_output=True,
		text=True,
	)
	return completed.stdout, completed.stderr, completed.returncode


def main() -> None:
	if len(sys.argv) != 2:
		print(f"Usage: {sys.argv[0]} COMMAND_FILE", file=sys.stderr)
		raise SystemExit(2)

	with open(sys.argv[1], encoding="utf-8") as command_file:
		commands = [line.strip() for line in command_file if line.strip()]

	results: list[tuple[str, str, int] | None] = [None] * len(commands)

	def worker(index: int, command: str) -> None:
		results[index] = run_command(command)

	threads = [
		threading.Thread(target=worker, args=(index, command))
		for index, command in enumerate(commands)
	]

	for thread in threads:
		thread.start()
	for thread in threads:
		thread.join()

	for command, result in zip(commands, results):
		assert result is not None
		stdout, stderr, return_code = result
		print(f"Command: {command}")
		print(f"stdout: {stdout}", end="" if stdout.endswith("\n") else "\n")
		print(f"stderr: {stderr}", end="" if stderr.endswith("\n") else "\n")
		print(f"return code: {return_code}")


if __name__ == "__main__":
	main()
