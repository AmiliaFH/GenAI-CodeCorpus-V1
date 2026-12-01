import argparse
import importlib.util
import os


def load_and_run_plugins(plugins_dir):
    for filename in sorted(os.listdir(plugins_dir)):
        if not filename.endswith(".py") or filename.startswith("_"):
            continue

        plugin_path = os.path.join(plugins_dir, filename)
        plugin_name = os.path.splitext(filename)[0]

        spec = importlib.util.spec_from_file_location(plugin_name, plugin_path)
        if spec is None or spec.loader is None:
            print(f"{plugin_name}: unable to load plugin")
            continue

        module = importlib.util.module_from_spec(spec)

        try:
            spec.loader.exec_module(module)

            if hasattr(module, "run") and callable(module.run):
                result = module.run()
                print(f"{plugin_name}: {result}")
            else:
                print(f"{plugin_name}: no callable run() function")

        except Exception as exc:
            print(f"{plugin_name}: error - {exc}")


def main():
    parser = argparse.ArgumentParser(
        description="Dynamically load and execute Python plugins."
    )
    parser.add_argument(
        "plugins_directory",
        help="Path to the directory containing Python plugin files",
    )
    args = parser.parse_args()

    if not os.path.isdir(args.plugins_directory):
        parser.error(
            f"Plugins directory does not exist or is not a directory: "
            f"{args.plugins_directory}"
        )

    load_and_run_plugins(args.plugins_directory)


if __name__ == "__main__":
    main()