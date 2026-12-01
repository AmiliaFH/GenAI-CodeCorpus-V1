"""
Dynamic Plugin Loader — Python 3.11
Discovers and executes .py plugin files from a given directory.

Usage:
    python plugin_loader.py <plugins_directory>
"""

import sys
import importlib.util
from pathlib import Path


def discover_plugins(plugins_dir: Path) -> list[Path]:
    """Return all .py files in the given directory (non-recursive)."""
    if not plugins_dir.exists():
        raise FileNotFoundError(f"Plugin directory not found: {plugins_dir}")
    if not plugins_dir.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {plugins_dir}")

    return sorted(plugins_dir.glob("*.py"))


def load_module(plugin_path: Path):
    """Load a Python file as a module using importlib.util."""
    module_name = plugin_path.stem                          # filename without .py
    spec = importlib.util.spec_from_file_location(module_name, plugin_path)

    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot create module spec for: {plugin_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)                         # executes the file
    return module


def run_plugin(plugin_path: Path) -> tuple[str, object]:
    """
    Load a plugin and call its run() function if present.

    Returns:
        (plugin_name, return_value)  — return_value is None if run() is absent.
    """
    name = plugin_path.stem
    module = load_module(plugin_path)

    if not hasattr(module, "run") or not callable(module.run):
        return name, None                                   # no run() — skip silently

    result = module.run()
    return name, result


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: python {Path(__file__).name} <plugins_directory>")
        sys.exit(1)

    plugins_dir = Path(sys.argv[1]).resolve()

    try:
        plugin_files = discover_plugins(plugins_dir)
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    if not plugin_files:
        print(f"No .py files found in: {plugins_dir}")
        return

    print(f"Discovered {len(plugin_files)} plugin(s) in: {plugins_dir}\n")
    print(f"{'Plugin':<30} {'Return Value'}")
    print("-" * 60)

    for path in plugin_files:
        try:
            name, result = run_plugin(path)
            tag = "(no run)" if result is None and not hasattr(
                load_module(path), "run"
            ) else ""
            print(f"{name:<30} {repr(result)!s:<25} {tag}")
        except Exception as exc:                            # noqa: BLE001
            print(f"{path.stem:<30} [ERROR] {exc}")


if __name__ == "__main__":
    main()
