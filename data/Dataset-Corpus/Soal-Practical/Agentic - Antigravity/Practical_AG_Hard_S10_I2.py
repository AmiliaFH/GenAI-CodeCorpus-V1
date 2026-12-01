#!/usr/bin/env python3
"""
scheduler.py — cron-like task scheduler for shell commands.

tasks.json format:
[
    {"name": "ping", "command": "echo hello", "interval_seconds": 10}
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

TASKS_FILE = "tasks.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)


# ── task runner ───────────────────────────────────────────────────────────────

class TaskRunner(threading.Thread):
    """Runs a single shell command on a fixed interval until stop() is called."""

    def __init__(self, name: str, command: str, interval: int) -> None:
        super().__init__(name=name, daemon=True)
        self.task_name  = name
        self.command    = command
        self.interval   = interval          # seconds
        self._stop_evt  = threading.Event()

    def stop(self) -> None:
        self._stop_evt.set()

    def run(self) -> None:
        log.info("[%s] started  (interval=%ds, cmd=%r)", self.task_name, self.interval, self.command)

        # Run immediately on first tick, then wait for the interval
        while not self._stop_evt.is_set():
            self._execute()
            # Use Event.wait so Ctrl-C / stop() can interrupt the sleep
            self._stop_evt.wait(timeout=self.interval)

        log.info("[%s] stopped", self.task_name)

    def _execute(self) -> None:
        log.info("[%s] running: %s", self.task_name, self.command)
        try:
            result = subprocess.run(
                self.command,
                shell=True,
                capture_output=True,
                text=True,
            )
            if result.stdout:
                for line in result.stdout.rstrip().splitlines():
                    log.info("[%s] stdout: %s", self.task_name, line)
            if result.stderr:
                for line in result.stderr.rstrip().splitlines():
                    log.warning("[%s] stderr: %s", self.task_name, line)
            log.info("[%s] exit code: %d", self.task_name, result.returncode)
        except Exception as exc:                      # noqa: BLE001
            log.error("[%s] exception: %s", self.task_name, exc)


# ── helpers ───────────────────────────────────────────────────────────────────

def load_tasks(path: str) -> list[dict]:
    tasks_path = Path(path)
    if not tasks_path.exists():
        log.error("tasks file not found: %s", tasks_path.resolve())
        sys.exit(1)

    with tasks_path.open() as fh:
        data = json.load(fh)

    if not isinstance(data, list) or not data:
        log.error("tasks.json must be a non-empty JSON array")
        sys.exit(1)

    validated: list[dict] = []
    for i, task in enumerate(data):
        missing = [k for k in ("name", "command", "interval_seconds") if k not in task]
        if missing:
            log.error("task[%d] is missing keys: %s — skipped", i, missing)
            continue
        if not isinstance(task["interval_seconds"], int) or task["interval_seconds"] < 1:
            log.error("task '%s' has invalid interval_seconds — skipped", task["name"])
            continue
        validated.append(task)

    if not validated:
        log.error("no valid tasks found in %s", path)
        sys.exit(1)

    return validated


# ── main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    tasks = load_tasks(TASKS_FILE)
    runners: list[TaskRunner] = []

    for t in tasks:
        runner = TaskRunner(
            name=t["name"],
            command=t["command"],
            interval=t["interval_seconds"],
        )
        runners.append(runner)

    # Graceful shutdown on SIGTERM (Docker, systemd, etc.)
    def _handle_sigterm(*_):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, _handle_sigterm)

    log.info("starting %d task(s) — press Ctrl+C to stop", len(runners))
    for r in runners:
        r.start()

    try:
        # Keep the main thread alive so KeyboardInterrupt can be caught
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("shutdown requested — stopping tasks …")
        for r in runners:
            r.stop()
        for r in runners:
            r.join(timeout=5)
        log.info("all tasks stopped — bye")


if __name__ == "__main__":
    main()
