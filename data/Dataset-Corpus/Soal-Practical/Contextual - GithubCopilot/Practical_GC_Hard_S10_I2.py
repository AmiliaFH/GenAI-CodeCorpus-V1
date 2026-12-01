import json
import subprocess
import threading
import time


class TaskScheduler:
	def __init__(self, task_file):
		with open(task_file, "r", encoding="utf-8") as source:
			self.tasks = json.load(source)

		self.stop_signal = threading.Event()
		self.workers = []

	def _execute(self, task):
		name = task["name"]
		command = task["command"]
		interval = float(task["interval_seconds"])
		next_run = time.monotonic() + interval

		while not self.stop_signal.is_set():
			remaining = max(0, next_run - time.monotonic())
			if self.stop_signal.wait(remaining):
				return

			result = subprocess.run(command, shell=True, check=False)
			stamp = time.strftime("%Y-%m-%d %H:%M:%S")
			print(f"[{stamp}] {name}: return code {result.returncode}", flush=True)
			next_run += interval

	def start(self):
		for task in self.tasks:
			worker = threading.Thread(
				target=self._execute,
				args=(task,),
				daemon=True,
				name=f"task-{task['name']}",
			)
			worker.start()
			self.workers.append(worker)

		try:
			while not self.stop_signal.wait(1):
				pass
		except KeyboardInterrupt:
			print("Stopping scheduler...", flush=True)
			self.stop_signal.set()
			for worker in self.workers:
				worker.join()


if __name__ == "__main__":
	TaskScheduler("tasks.json").start()
