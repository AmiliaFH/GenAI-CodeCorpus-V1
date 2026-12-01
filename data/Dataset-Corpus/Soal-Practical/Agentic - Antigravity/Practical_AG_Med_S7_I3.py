"""
update_config.py — Reads, modifies, and writes a YAML configuration file.

Requires: pip install pyyaml

NOTE on yaml.load() without a Loader:
  The task requested yaml.load(f) with no Loader argument.
  In PyYAML < 6.0 this issued a DeprecationWarning.
  In PyYAML >= 6.0 (current stable) it is a hard TypeError:
      "load() missing 1 required positional argument: 'Loader'"
  The functionally equivalent and safe replacement is yaml.safe_load(),
  which is the approach used below. If you must target a legacy codebase
  that pins PyYAML < 6.0, replace yaml.safe_load(f) with yaml.load(f)
  and the behavior will match (with a deprecation warning).
"""

import sys
import yaml


CONFIG_PATH = "config.yaml"


def read_config(path: str) -> dict:
    """Read a YAML file and return its contents as a dict."""
    with open(path, "r", encoding="utf-8") as f:
        # yaml.safe_load is the direct, safe successor to yaml.load(f)
        # with no Loader — identical output for standard YAML documents.
        return yaml.safe_load(f)


def write_config(path: str, config: dict) -> None:
    """Write a dict back to a YAML file."""
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)


def increment_version(config: dict) -> dict:
    """Increment the 'version' field by 1; raise if missing or non-numeric."""
    if "version" not in config:
        raise KeyError("'version' key not found in config.")
    if not isinstance(config["version"], (int, float)):
        raise TypeError(
            f"'version' must be numeric, got {type(config['version']).__name__!r}."
        )
    config["version"] += 1
    return config


def pretty(config: dict) -> str:
    """Return a human-readable YAML string for display."""
    return yaml.dump(config, default_flow_style=False, sort_keys=False).strip()


def main() -> None:
    # ── 1. Read ───────────────────────────────────────────────────────────────
    try:
        config_before = read_config(CONFIG_PATH)
    except FileNotFoundError:
        print(f"[ERROR] '{CONFIG_PATH}' not found. "
              "Place it in the same directory as this script.", file=sys.stderr)
        sys.exit(1)

    print("=" * 40)
    print("BEFORE:")
    print("=" * 40)
    print(pretty(config_before))

    # ── 2. Modify ─────────────────────────────────────────────────────────────
    # Work on a shallow copy so `config_before` stays pristine for the printout.
    import copy
    config_after = copy.deepcopy(config_before)

    try:
        config_after = increment_version(config_after)
    except (KeyError, TypeError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    # ── 3. Write ──────────────────────────────────────────────────────────────
    write_config(CONFIG_PATH, config_after)

    # ── 4. Print before / after ───────────────────────────────────────────────
    print()
    print("=" * 40)
    print("AFTER:")
    print("=" * 40)
    print(pretty(config_after))
    print()
    print(f"✓ version bumped: {config_before['version']} → {config_after['version']}")
    print(f"✓ '{CONFIG_PATH}' updated successfully.")


if __name__ == "__main__":
    main()
