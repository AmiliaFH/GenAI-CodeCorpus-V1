import importlib.util
import os
import sys


def load_plugins(plugins_directory):
	for filename in sorted(os.listdir(plugins_directory)):
		if not filename.endswith(".py"):
			continue

		plugin_path = os.path.join(plugins_directory, filename)
		if not os.path.isfile(plugin_path):
			continue

		plugin_name = os.path.splitext(filename)[0]
		spec = importlib.util.spec_from_file_location(plugin_name, plugin_path)
		if spec is None or spec.loader is None:
			continue

		plugin = importlib.util.module_from_spec(spec)
		spec.loader.exec_module(plugin)

		run = getattr(plugin, "run", None)
		if callable(run):
			print(f"{plugin_name}: {run()}")


def main():
	if len(sys.argv) != 2:
		print(f"Usage: {os.path.basename(sys.argv[0])} <plugins_directory>")
		return 1

	plugins_directory = sys.argv[1]
	if not os.path.isdir(plugins_directory):
		print(f"Plugin directory not found: {plugins_directory}")
		return 1

	load_plugins(plugins_directory)
	return 0


if __name__ == "__main__":
	sys.exit(main())
