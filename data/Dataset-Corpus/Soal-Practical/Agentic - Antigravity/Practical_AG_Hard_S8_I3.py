#!/usr/bin/env python3.11
"""
Dynamic Plugin Loader
Discovers and executes .py plugins from a given directory.
Usage: python plugin_loader.py <plugins_directory>
"""

import sys
import importlib.util
from pathlib import Path


def discover_plugins(plugins_dir: Path) -> list[Path]:
    """Return all .py files in the given directory (non-recursive)."""
    if not plugins_dir.exists():
        raise FileNotFoundError(f"Plugins directory not found: {plugins_dir}")
    if not plugins_dir.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {plugins_dir}")
    return sorted(plugins_dir.glob("*.py"))


def load_module(plugin_path: Path):
    """Load a .py file as a module using importlib.util."""
    module_name = plugin_path.stem  # filename without extension
    spec = importlib.util.spec_from_file_location(module_name, plugin_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot create module spec for: {plugin_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_plugin(plugin_path: Path) -> tuple[str, object, str | None]:
    """
    Load a plugin and call its run() function if present.
    Returns (plugin_name, return_value, error_message).
    """
    name = plugin_path.stem
    try:
        module = load_module(plugin_path)
    except Exception as exc:
        return name, None, f"Load error: {exc}"

    if not hasattr(module, "run"):
        return name, None, "No run() function defined"

    if not callable(module.run):
        return name, None, "run is not callable"

    try:
        result = module.run()
        return name, result, None
    except Exception as exc:
        return name, None, f"Runtime error: {exc}"


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <plugins_directory>", file=sys.stderr)
        sys.exit(1)

    plugins_dir = Path(sys.argv[1]).resolve()

    try:
        plugin_files = discover_plugins(plugins_dir)
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if not plugin_files:
        print(f"No .py files found in: {plugins_dir}")
        return

    print(f"Discovered {len(plugin_files)} plugin(s) in: {plugins_dir}\n")
    print(f"{'Plugin':<20} {'Result':<40} {'Status'}")
    print("-" * 70)

    for plugin_path in plugin_files:
        name, result, error = run_plugin(plugin_path)
        if error:
            print(f"{name:<20} {'—':<40} ERROR: {error}")
        else:
            print(f"{name:<20} {str(result):<40} OK")


if __name__ == "__main__":
    main()
