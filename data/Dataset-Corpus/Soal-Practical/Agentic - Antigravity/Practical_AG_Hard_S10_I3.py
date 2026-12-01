#!/usr/bin/env python3
"""
scheduler.py — cron-like task scheduler for shell commands.

tasks.json format:
[
  {"name": "ping", "command": "echo pong", "interval_seconds": 10}
]
"""

import json
import logging
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

# ── logging ────────────────────────────────────────────────────────────────────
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

TASKS_FILE = Path("tasks.json")


# ── task runner ────────────────────────────────────────────────────────────────
class TaskRunner(threading.Thread):
    """Runs a single task repeatedly at a fixed interval."""

    def __init__(self, name: str, command: str, interval: int, stop_event: threading.Event):
        super().__init__(name=name, daemon=True)
        self.task_name = name
        self.command = command
        self.interval = interval
        self._stop_event = stop_event

    def run(self) -> None:
        log.info("[%s] started  (every %ds)  cmd=%r", self.task_name, self.interval, self.command)
        # Stagger first run so all tasks don't fire at once
        if self._stop_event.wait(timeout=0):
            return

        while not self._stop_event.is_set():
            self._execute()
            # Sleep in small chunks so Ctrl-C is responsive
            deadline = time.monotonic() + self.interval
            while not self._stop_event.is_set():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                self._stop_event.wait(timeout=min(remaining, 0.5))

    def _execute(self) -> None:
        log.info("[%s] executing: %s", self.task_name, self.command)
        try:
            result = subprocess.run(
                self.command,
                shell=True,
                capture_output=True,
                text=True,
            )
            rc = result.returncode
            if result.stdout.strip():
                for line in result.stdout.strip().splitlines():
                    log.info("[%s] stdout: %s", self.task_name, line)
            if result.stderr.strip():
                for line in result.stderr.strip().splitlines():
                    log.warning("[%s] stderr: %s", self.task_name, line)
            level = logging.INFO if rc == 0 else logging.ERROR
            log.log(level, "[%s] finished  rc=%d", self.task_name, rc)
        except Exception as exc:  # noqa: BLE001
            log.exception("[%s] unexpected error: %s", self.task_name, exc)


# ── loader ─────────────────────────────────────────────────────────────────────
def load_tasks(path: Path) -> list[dict]:
    if not path.exists():
        log.error("Task file not found: %s", path)
        sys.exit(1)

    with path.open(encoding="utf-8") as fh:
        raw = json.load(fh)

    if not isinstance(raw, list) or not raw:
        log.error("tasks.json must be a non-empty JSON array")
        sys.exit(1)

    tasks: list[dict] = []
    for i, item in enumerate(raw):
        missing = [k for k in ("name", "command", "interval_seconds") if k not in item]
        if missing:
            log.error("Task #%d is missing keys: %s", i, missing)
            sys.exit(1)
        if not isinstance(item["interval_seconds"], int) or item["interval_seconds"] < 1:
            log.error("Task %r: interval_seconds must be a positive integer", item["name"])
            sys.exit(1)
        tasks.append(item)

    return tasks


# ── main ───────────────────────────────────────────────────────────────────────
def main() -> None:
    tasks = load_tasks(TASKS_FILE)
    stop_event = threading.Event()

    # Graceful shutdown on SIGINT / SIGTERM
    def _shutdown(signum, _frame):
        sig_name = signal.Signals(signum).name
        log.info("Received %s — shutting down …", sig_name)
        stop_event.set()

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    runners: list[TaskRunner] = []
    for task in tasks:
        runner = TaskRunner(
            name=task["name"],
            command=task["command"],
            interval=task["interval_seconds"],
            stop_event=stop_event,
        )
        runners.append(runner)
        runner.start()

    log.info("Scheduler running with %d task(s). Press Ctrl+C to stop.", len(runners))

    # Block until shutdown
    try:
        while not stop_event.is_set():
            time.sleep(0.5)
    except KeyboardInterrupt:
        stop_event.set()

    # Wait for all threads to finish their current execution
    for runner in runners:
        runner.join(timeout=10)

    log.info("All tasks stopped. Bye!")


if __name__ == "__main__":
    main()
