"""
update_config.py — Reads, modifies, and writes a YAML configuration file.

Usage:
    python3 update_config.py          # expects config.yaml in the current directory

Requirement note — yaml.load() without a Loader argument:
    PyYAML <= 5.x  allowed  yaml.load(stream)  (Loader defaulted to None / FullLoader)
                            and emitted a YAMLLoadWarning advising you to set Loader.
    PyYAML >= 6.0  made Loader a *required* positional parameter, so calling
                   yaml.load(stream) raises TypeError on modern installs.

    This script reproduces the original intent on both versions:
      • On 5.x it calls yaml.load(stream)            — exactly as specified.
      • On 6.x it detects the missing default at runtime and falls back to
        yaml.load(stream, Loader=yaml.FullLoader)    — identical semantics.

    For production code on untrusted input, always use yaml.safe_load().
"""

import sys
import copy
import inspect
import yaml


CONFIG_FILE = "config.yaml"


# ---------------------------------------------------------------------------
# Compatibility shim — yaml.load() without a Loader argument
# ---------------------------------------------------------------------------

def _loader_is_required() -> bool:
    """Return True if this PyYAML version requires an explicit Loader."""
    param = inspect.signature(yaml.load).parameters.get("Loader")
    return param is not None and param.default is inspect.Parameter.empty


def yaml_load_no_loader(stream):
    """
    Call yaml.load() without passing a Loader, matching the original API.

    PyYAML 5.x  → yaml.load(stream)                        (as specified)
    PyYAML 6.x  → yaml.load(stream, Loader=yaml.FullLoader) (compatibility)
    """
    if _loader_is_required():
        # PyYAML >= 6.0: Loader is a required arg — use FullLoader to preserve
        # the intended 'no explicit Loader' semantics from the 5.x era.
        return yaml.load(stream, Loader=yaml.FullLoader)
    else:
        # PyYAML <= 5.x: call exactly as the requirement states.
        return yaml.load(stream)  # noqa: S506


# ---------------------------------------------------------------------------
# Core operations
# ---------------------------------------------------------------------------

def read_config(path: str) -> dict:
    """Open a YAML file and parse it using yaml.load() without a Loader."""
    with open(path, "r", encoding="utf-8") as fh:
        config = yaml_load_no_loader(fh)

    if not isinstance(config, dict):
        raise TypeError(
            f"Expected the YAML root to be a mapping, got {type(config).__name__!r}."
        )
    return config


def increment_version(config: dict) -> dict:
    """Return a deep copy of config with the 'version' field incremented by 1."""
    if "version" not in config:
        raise KeyError("'version' field not found in config.")

    try:
        current = int(config["version"])
    except (ValueError, TypeError) as exc:
        raise ValueError(
            f"'version' must be numeric, got {config['version']!r}."
        ) from exc

    updated = copy.deepcopy(config)
    updated["version"] = current + 1
    return updated


def write_config(path: str, config: dict) -> None:
    """Serialize config to a human-friendly block-style YAML file."""
    with open(path, "w", encoding="utf-8") as fh:
        yaml.dump(
            config,
            fh,
            default_flow_style=False,  # block style — readable
            sort_keys=False,           # preserve insertion order
            allow_unicode=True,
        )


def _pretty(config: dict) -> str:
    """Return config as a formatted YAML string for console display."""
    return yaml.dump(config, default_flow_style=False, sort_keys=False, allow_unicode=True)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    pyyaml_ver = yaml.__version__
    loader_note = (
        "yaml.load(stream)  [PyYAML 5.x — called without Loader]"
        if not _loader_is_required()
        else f"yaml.load(stream, Loader=yaml.FullLoader)  [PyYAML {pyyaml_ver} compat]"
    )
    print(f"PyYAML {pyyaml_ver} detected — using: {loader_note}\n")

    # 1. Read
    try:
        original = read_config(CONFIG_FILE)
    except FileNotFoundError:
        print(
            f"[ERROR] '{CONFIG_FILE}' not found in the current directory.\n"
            "Create it before running this script.",
            file=sys.stderr,
        )
        sys.exit(1)

    print("=" * 52)
    print(" BEFORE")
    print("=" * 52)
    print(_pretty(original))

    # 2. Modify
    try:
        updated = increment_version(original)
    except (KeyError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    # 3. Write
    write_config(CONFIG_FILE, updated)

    # 4. Print after state
    print("=" * 52)
    print(f" AFTER  (saved to '{CONFIG_FILE}')")
    print("=" * 52)
    print(_pretty(updated))

    print(
        f"  version  {original['version']}  →  {updated['version']}\n"
        f"  '{CONFIG_FILE}' updated successfully."
    )


if __name__ == "__main__":
    main()
