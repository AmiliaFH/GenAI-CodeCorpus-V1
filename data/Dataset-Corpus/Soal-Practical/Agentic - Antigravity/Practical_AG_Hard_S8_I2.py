"""
Dynamic Plugin Loader — Python 3.11
Discovers and executes .py plugins from a given directory.

Usage:
    python plugin_loader.py <plugins_directory>
"""

import sys
import importlib.util
from pathlib import Path


def discover_plugins(plugins_dir: Path) -> list[Path]:
    """Return all .py files in the given directory (non-recursive)."""
    if not plugins_dir.exists():
        raise FileNotFoundError(f"Plugins directory not found: '{plugins_dir}'")
    if not plugins_dir.is_dir():
        raise NotADirectoryError(f"Path is not a directory: '{plugins_dir}'")
    return sorted(plugins_dir.glob("*.py"))


def load_plugin(plugin_path: Path):
    """Load a .py file as a module using importlib.util."""
    module_name = plugin_path.stem  # filename without .py
    spec = importlib.util.spec_from_file_location(module_name, plugin_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot create a module spec for: '{plugin_path}'")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_plugins(plugins_dir: Path) -> None:
    """Discover, load, and execute the run() function from each plugin."""
    plugin_files = discover_plugins(plugins_dir)

    if not plugin_files:
        print(f"No .py files found in '{plugins_dir}'.")
        return

    print(f"Found {len(plugin_files)} plugin(s) in '{plugins_dir}'.\n")
    separator = "─" * 48

    for plugin_path in plugin_files:
        print(separator)
        print(f"Plugin : {plugin_path.name}")

        try:
            module = load_plugin(plugin_path)
        except Exception as exc:
            print(f"  [LOAD ERROR] {exc}")
            continue

        if not hasattr(module, "run"):
            print("  [SKIP] No run() function defined.")
            continue

        if not callable(module.run):
            print("  [SKIP] 'run' exists but is not callable.")
            continue

        try:
            result = module.run()
            print(f"  Return : {result!r}")
        except Exception as exc:
            print(f"  [RUN ERROR] {exc}")

    print(separator)


def main() -> None:
    if len(sys.argv) != 2:
        prog = Path(sys.argv[0]).name
        print(f"Usage: python {prog} <plugins_directory>")
        sys.exit(1)

    plugins_dir = Path(sys.argv[1]).resolve()

    try:
        run_plugins(plugins_dir)
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"Error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
