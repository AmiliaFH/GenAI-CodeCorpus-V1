import json
import subprocess
import threading
import time


TASKS_FILE = "tasks.json"


def load_tasks():
    with open(TASKS_FILE, "r", encoding="utf-8") as file:
        tasks = json.load(file)

    if not isinstance(tasks, list):
        raise ValueError("tasks.json must contain a JSON list.")

    for task in tasks:
        if not all(key in task for key in ("name", "command", "interval_seconds")):
            raise ValueError(
                "Each task must contain name, command, and interval_seconds."
            )

        if not isinstance(task["name"], str):
            raise ValueError("Task name must be a string.")

        if not isinstance(task["command"], str):
            raise ValueError("Task command must be a string.")

        if not isinstance(task["interval_seconds"], int) or task["interval_seconds"] <= 0:
            raise ValueError("interval_seconds must be a positive integer.")

    return tasks


def log_execution(task_name, return_code):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    print(
        f"[{timestamp}] Task '{task_name}' finished "
        f"with return code {return_code}",
        flush=True,
    )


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
                check=False,
            )
            log_execution(name, result.returncode)
        except Exception as exc:
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            print(
                f"[{timestamp}] Task '{name}' failed to execute: {exc}",
                flush=True,
            )

        elapsed = time.time() - start_time
        sleep_time = max(0, interval - elapsed)

        try:
            time.sleep(sleep_time)
        except KeyboardInterrupt:
            break


def main():
    try:
        tasks = load_tasks()
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Failed to load {TASKS_FILE}: {exc}")
        return 1

    if not tasks:
        print("No tasks found in tasks.json.")
        return 0

    threads = []

    for task in tasks:
        thread = threading.Thread(
            target=run_task,
            args=(task,),
            name=task["name"],
            daemon=True,
        )
        thread.start()
        threads.append(thread)

    print(
        f"Scheduler started with {len(threads)} task(s). "
        "Press Ctrl+C to stop.",
        flush=True,
    )

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nScheduler interrupted. Stopping...", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())