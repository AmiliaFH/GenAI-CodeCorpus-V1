import json
import subprocess
import threading
import time


def load_tasks(filename):
	with open(filename, "r", encoding="utf-8") as file:
		return json.load(file)


def log_result(task_name, return_code):
	stamp = time.strftime("%Y-%m-%d %H:%M:%S")
	print(f"[{stamp}] {task_name}: return code {return_code}", flush=True)


def task_loop(task, shutdown):
	name = task["name"]
	command = task["command"]
	interval = float(task["interval_seconds"])
	next_execution = time.monotonic() + interval

	while not shutdown.is_set():
		wait_time = max(0, next_execution - time.monotonic())
		if shutdown.wait(wait_time):
			break

		result = subprocess.run(command, shell=True, check=False)
		log_result(name, result.returncode)
		next_execution += interval


def start_scheduler(tasks):
	shutdown = threading.Event()
	workers = [
		threading.Thread(target=task_loop, args=(task, shutdown))
		for task in tasks
	]

	for worker in workers:
		worker.start()

	try:
		while not shutdown.wait(1):
			pass
	except KeyboardInterrupt:
		print("Stopping scheduler...", flush=True)
		shutdown.set()
		for worker in workers:
			worker.join()


def main():
	tasks = load_tasks("tasks.json")
	start_scheduler(tasks)


if __name__ == "__main__":
	main()
