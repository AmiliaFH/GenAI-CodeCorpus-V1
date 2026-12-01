import importlib.util
import os
import sys


def load_plugin(plugin_path):
	plugin_name = os.path.splitext(os.path.basename(plugin_path))[0]
	spec = importlib.util.spec_from_file_location(plugin_name, plugin_path)
	if spec is None or spec.loader is None:
		return None

	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


def load_plugins(plugins_directory):
	for entry in sorted(os.scandir(plugins_directory), key=lambda item: item.name):
		if not entry.is_file() or not entry.name.endswith(".py"):
			continue

		plugin = load_plugin(entry.path)
		if plugin is None:
			continue

		run_function = getattr(plugin, "run", None)
		if callable(run_function):
			plugin_name = os.path.splitext(entry.name)[0]
			print(f"{plugin_name}: {run_function()}")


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
