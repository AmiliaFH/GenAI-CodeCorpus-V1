"""Aggregate severities from log files and alert on critical entries."""

import re
import os
import subprocess
import sys

LOG_PATTERN = re.compile(
	r"^\s*(?:(?P<timestamp>\[?(?P<date>\d{4}-\d{2}-\d{2})"
	r"(?:[T ]\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:?\d{2})?)?\]?)[ :|-]+)?"
	r"(?P<severity>CRITICAL|ERROR|WARNING|WARN|INFO|DEBUG)"
	r"(?:\s*[:|-]\s*|\s+)"
	r"(?P<message>.+?)\s*$",
	re.IGNORECASE,
)

SEVERITIES = ("CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG")


def parse_log_line(line):
	"""Return the normalized severity and message for a matching line."""
	match = LOG_PATTERN.match(line)
	if not match:
		return None

	severity = match.group("severity").upper()
	if severity == "WARN":
		severity = "WARNING"
	return severity, match.group("message")


def alert_critical(line):
	"""Run the configured shell alert command for a critical log line."""
	command = os.environ.get("LOG_ALERT_COMMAND", "echo ALERT")
	subprocess.run(
		f'{command} "{line.rstrip().replace(chr(34), chr(92) + chr(34))}"',
		shell=True,
		check=False,
	)


def aggregate_logs(directory):
	"""Scan .log files in *directory* and return counts by severity."""
	counts = {severity: 0 for severity in SEVERITIES}
	for filename in sorted(os.listdir(directory)):
		if not filename.lower().endswith(".log"):
			continue

		path = os.path.join(directory, filename)
		if not os.path.isfile(path):
			continue

		with open(path, "r", encoding="utf-8", errors="replace") as log_file:
			for line in log_file:
				parsed = parse_log_line(line)
				if parsed is None:
					continue
				severity, _ = parsed
				counts[severity] += 1
				if severity == "CRITICAL":
					alert_critical(line)

	return counts


def main():
	directory = sys.argv[1] if len(sys.argv) > 1 else "."
	counts = aggregate_logs(directory)
	print("Aggregated log report:")
	for severity in SEVERITIES:
		print(f"{severity}: {counts[severity]}")


if __name__ == "__main__":
	main()
