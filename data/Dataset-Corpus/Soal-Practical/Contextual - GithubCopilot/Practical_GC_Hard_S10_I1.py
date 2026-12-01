import json
import subprocess
import threading
import time


def run_task(task, stop_event):
	"""Execute a task repeatedly until the scheduler is stopped."""
	name = task["name"]
	command = task["command"]
	interval = task["interval_seconds"]

	while not stop_event.wait(interval):
		completed = subprocess.run(command, shell=True, check=False)
		timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
		print(f"[{timestamp}] {name}: return code {completed.returncode}", flush=True)


def main():
	with open("tasks.json", "r", encoding="utf-8") as task_file:
		tasks = json.load(task_file)

	stop_event = threading.Event()
	threads = []

	for task in tasks:
		thread = threading.Thread(target=run_task, args=(task, stop_event))
		thread.start()
		threads.append(thread)

	try:
		while True:
			time.sleep(1)
	except KeyboardInterrupt:
		print("Stopping scheduler...", flush=True)
		stop_event.set()
		for thread in threads:
			thread.join()


if __name__ == "__main__":
	main()
