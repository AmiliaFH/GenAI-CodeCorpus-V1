import json
import subprocess
import threading
import time
from datetime import datetime


TASKS_FILE = "tasks.json"


def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}", flush=True)


def run_task(task):
    name = task["name"]
    command = task["command"]
    interval = task["interval_seconds"]

    while True:
        start_time = time.time()

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True
            )

            log(f"Task '{name}' executed with return code {result.returncode}")

            if result.stdout.strip():
                log(f"Task '{name}' output: {result.stdout.strip()}")

            if result.stderr.strip():
                log(f"Task '{name}' error: {result.stderr.strip()}")

        except Exception as exc:
            log(f"Task '{name}' failed: {exc}")

        elapsed = time.time() - start_time
        sleep_time = max(0, interval - elapsed)

        time.sleep(sleep_time)


def load_tasks():
    with open(TASKS_FILE, "r", encoding="utf-8") as file:
        tasks = json.load(file)

    if not isinstance(tasks, list):
        raise ValueError("tasks.json must contain a list of task definitions.")

    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("Each task must be a JSON object.")

        required_fields = {"name", "command", "interval_seconds"}
        if not required_fields.issubset(task):
            raise ValueError(
                "Each task must contain 'name', 'command', and 'interval_seconds'."
            )

        if not isinstance(task["name"], str):
            raise ValueError("'name' must be a string.")

        if not isinstance(task["command"], str):
            raise ValueError("'command' must be a string.")

        if not isinstance(task["interval_seconds"], int):
            raise ValueError("'interval_seconds' must be an integer.")

        if task["interval_seconds"] <= 0:
            raise ValueError("'interval_seconds' must be greater than zero.")

    return tasks


def main():
    try:
        tasks = load_tasks()
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        log(f"Failed to load tasks: {exc}")
        return

    if not tasks:
        log("No tasks found in tasks.json.")
        return

    threads = []

    for task in tasks:
        thread = threading.Thread(
            target=run_task,
            args=(task,),
            name=f"Task-{task['name']}",
            daemon=True
        )
        thread.start()
        threads.append(thread)

        log(
            f"Started task '{task['name']}' "
            f"with interval {task['interval_seconds']} seconds"
        )

    log("Scheduler is running. Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log("Scheduler interrupted. Shutting down.")


if __name__ == "__main__":
    main()