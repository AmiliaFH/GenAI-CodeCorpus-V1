#!/usr/bin/env python3.11
"""
Cron-like task scheduler that runs shell commands at specified intervals.
Reads task definitions from tasks.json and executes each in its own thread.
"""

import json
import logging
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

# ── Logging setup ─────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("scheduler.log", encoding="utf-8"),
    ],
)
log = logging.getLogger("scheduler")

# ── Constants ─────────────────────────────────────────────────────────────────

TASKS_FILE = Path("tasks.json")

# ── Task runner ───────────────────────────────────────────────────────────────

def run_task(task: dict, stop_event: threading.Event) -> None:
    """
    Worker thread: execute *task["command"]* every *task["interval_seconds"]* seconds
    until *stop_event* is set.
    """
    name: str = task["name"]
    command: str = task["command"]
    interval: int = int(task["interval_seconds"])

    log.info("Task %-20s registered  (interval=%ds, command=%r)", name, interval, command)

    while not stop_event.is_set():
        start = datetime.now()
        log.info("Task %-20s STARTING   at %s", name, start.strftime("%H:%M:%S"))

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
            )
            rc = result.returncode
            level = logging.INFO if rc == 0 else logging.WARNING

            log.log(
                level,
                "Task %-20s FINISHED   rc=%d  duration=%.2fs",
                name,
                rc,
                (datetime.now() - start).total_seconds(),
            )

            if result.stdout.strip():
                for line in result.stdout.strip().splitlines():
                    log.info("Task %-20s stdout: %s", name, line)

            if result.stderr.strip():
                for line in result.stderr.strip().splitlines():
                    log.warning("Task %-20s stderr: %s", name, line)

        except Exception as exc:  # noqa: BLE001
            log.error("Task %-20s ERROR:     %s", name, exc)

        # Sleep in small slices so we can react to stop_event promptly.
        deadline = time.monotonic() + interval
        while time.monotonic() < deadline and not stop_event.is_set():
            time.sleep(min(1.0, deadline - time.monotonic()))

    log.info("Task %-20s stopped.", name)

# ── Entry point ───────────────────────────────────────────────────────────────

def load_tasks(path: Path) -> list[dict]:
    """Load and validate task definitions from a JSON file."""
    if not path.exists():
        log.error("Tasks file not found: %s", path)
        sys.exit(1)

    with path.open(encoding="utf-8") as fh:
        tasks = json.load(fh)

    if not isinstance(tasks, list) or not tasks:
        log.error("tasks.json must be a non-empty JSON array.")
        sys.exit(1)

    required = {"name", "command", "interval_seconds"}
    for i, task in enumerate(tasks):
        missing = required - task.keys()
        if missing:
            log.error("Task #%d is missing fields: %s", i, missing)
            sys.exit(1)
        if int(task["interval_seconds"]) < 1:
            log.error("Task %r: interval_seconds must be >= 1", task["name"])
            sys.exit(1)

    return tasks


def main() -> None:
    tasks = load_tasks(TASKS_FILE)
    stop_event = threading.Event()

    # ── Signal handler for clean shutdown ──────────────────────────────────
    def _shutdown(signum, frame):  # noqa: ANN001
        log.info("Shutdown signal received — stopping all tasks…")
        stop_event.set()

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    # ── Spawn one thread per task ──────────────────────────────────────────
    threads: list[threading.Thread] = []
    for task in tasks:
        t = threading.Thread(
            target=run_task,
            args=(task, stop_event),
            name=task["name"],
            daemon=True,
        )
        t.start()
        threads.append(t)

    log.info("Scheduler running with %d task(s). Press Ctrl+C to stop.", len(threads))

    # Keep the main thread alive until stop_event is set.
    try:
        while not stop_event.is_set():
            time.sleep(0.5)
    except KeyboardInterrupt:
        _shutdown(None, None)

    # Wait for all threads to finish their current sleep cycle.
    for t in threads:
        t.join(timeout=10)

    log.info("All tasks stopped. Goodbye.")


if __name__ == "__main__":
    main()
