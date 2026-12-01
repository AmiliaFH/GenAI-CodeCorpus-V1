#!/usr/bin/env python3

import importlib.util
import os
import sys


def load_and_run_plugins(plugins_dir):
    if not os.path.isdir(plugins_dir):
        print(f"Error: Directory not found: {plugins_dir}", file=sys.stderr)
        return 1

    for filename in sorted(os.listdir(plugins_dir)):
        if not filename.endswith(".py") or filename.startswith("_"):
            continue

        plugin_name = os.path.splitext(filename)[0]
        plugin_path = os.path.join(plugins_dir, filename)

        try:
            spec = importlib.util.spec_from_file_location(
                plugin_name,
                plugin_path
            )

            if spec is None or spec.loader is None:
                print(f"{plugin_name}: Could not load module")
                continue

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            run_function = getattr(module, "run", None)

            if callable(run_function):
                result = run_function()
                print(f"{plugin_name}: {result}")
            else:
                print(f"{plugin_name}: No run() function found")

        except Exception as exc:
            print(f"{plugin_name}: Error - {exc}", file=sys.stderr)

    return 0


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <plugins_directory>", file=sys.stderr)
        return 1

    return load_and_run_plugins(sys.argv[1])


if __name__ == "__main__":
    sys.exit(main())