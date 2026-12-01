#!/usr/bin/env python3
"""
update_config.py — Read, modify, and write a YAML configuration file.

Behaviour:
  1. Reads  'config.yaml' using yaml.load() (no Loader argument).
  2. Increments the top-level 'version' field by 1.
  3. Writes the modified config back to 'config.yaml'.
  4. Prints the before and after states.

PyYAML compatibility note
─────────────────────────
  • PyYAML < 5.1  : yaml.load(f) works silently.
  • PyYAML 5.1–5.x: yaml.load(f) works but emits a DeprecationWarning.
  • PyYAML ≥ 6.0  : yaml.load() requires a Loader keyword; the bare call
                    raises TypeError.  This script detects that case and
                    retries with Loader=yaml.FullLoader so the rest of
                    the specified behaviour is preserved unchanged.

Run:
  python update_config.py
  python update_config.py --create-sample   # bootstrap a sample config.yaml
"""

import sys
import os
import argparse
import warnings

# ── Dependency check ────────────────────────────────────────────────────────
try:
    import yaml
except ImportError:
    sys.exit(
        "PyYAML is not installed.\n"
        "Install it with:  pip install pyyaml"
    )

CONFIG_FILE = "config.yaml"


# ── Helpers ─────────────────────────────────────────────────────────────────

def _yaml_load(stream):
    """
    Call yaml.load() WITHOUT a Loader argument, exactly as specified.

    PyYAML ≥ 6.0 made the Loader parameter required and raises TypeError
    if it is omitted.  When that happens we fall back to FullLoader (which
    is the safe, recommended default) so the script remains executable on
    any PyYAML version while honouring the 'no Loader' intent.
    """
    try:
        # ── specified behaviour: no Loader argument ──────────────────────
        with warnings.catch_warnings():
            # Surface DeprecationWarning on PyYAML 5.x so callers are aware.
            warnings.simplefilter("always", DeprecationWarning)
            return yaml.load(stream)          # <── no Loader, as required
    except TypeError as exc:
        if "Loader" in str(exc):
            # PyYAML ≥ 6.0 – retry with FullLoader (safe equivalent).
            stream.seek(0)
            print(
                f"[info] PyYAML {yaml.__version__} requires a Loader; "
                "using yaml.FullLoader as the safe fallback.\n",
                file=sys.stderr,
            )
            return yaml.load(stream, Loader=yaml.FullLoader)
        raise  # unrelated TypeError – re-raise


def read_config(path: str) -> dict:
    """Open *path* and parse it as YAML."""
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"'{path}' not found.  "
            "Run with --create-sample to generate a starter file."
        )
    with open(path, "r", encoding="utf-8") as fh:
        data = _yaml_load(fh)
    if not isinstance(data, dict):
        raise ValueError(
            f"Expected a YAML mapping at the top level of '{path}', "
            f"got {type(data).__name__}."
        )
    return data


def write_config(path: str, data: dict) -> None:
    """Serialise *data* to *path* as YAML (block style, sorted keys)."""
    with open(path, "w", encoding="utf-8") as fh:
        yaml.dump(data, fh, default_flow_style=False, sort_keys=False)


def increment_version(config: dict) -> dict:
    """Return a *copy* of *config* with the 'version' field incremented."""
    if "version" not in config:
        raise KeyError(
            "The config does not contain a 'version' field. "
            "Add  version: <integer>  to your config.yaml and try again."
        )
    version_value = config["version"]
    if not isinstance(version_value, (int, float)):
        raise TypeError(
            f"'version' must be a number, got {type(version_value).__name__!r} "
            f"({version_value!r})."
        )
    updated = dict(config)          # shallow copy – sufficient for a flat version field
    updated["version"] = int(version_value) + 1
    return updated


def pretty(data: dict) -> str:
    """Return *data* formatted as an indented YAML string."""
    return yaml.dump(data, default_flow_style=False, sort_keys=False)


def create_sample_config(path: str) -> None:
    """Write a minimal sample config.yaml to *path*."""
    sample = {
        "version": 1,
        "app": {
            "name": "MyApp",
            "debug": False,
            "log_level": "INFO",
        },
        "database": {
            "host": "localhost",
            "port": 5432,
            "name": "mydb",
        },
    }
    write_config(path, sample)
    print(f"Sample config written to '{path}'.")


# ── Entry point ──────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Increment the 'version' field in config.yaml."
    )
    parser.add_argument(
        "--create-sample",
        action="store_true",
        help="Create a sample config.yaml in the current directory and exit.",
    )
    parser.add_argument(
        "--file",
        default=CONFIG_FILE,
        metavar="PATH",
        help=f"Path to the YAML config file (default: {CONFIG_FILE}).",
    )
    args = parser.parse_args()

    if args.create_sample:
        create_sample_config(args.file)
        return

    # 1. Read ────────────────────────────────────────────────────────────────
    config_before = read_config(args.file)

    # 2. Print BEFORE state ──────────────────────────────────────────────────
    separator = "─" * 40
    print(f"\n{'BEFORE':^40}")
    print(separator)
    print(pretty(config_before).rstrip())
    print()

    # 3. Modify: increment version ───────────────────────────────────────────
    config_after = increment_version(config_before)

    # 4. Write back ──────────────────────────────────────────────────────────
    write_config(args.file, config_after)

    # 5. Print AFTER state ───────────────────────────────────────────────────
    print(f"\n{'AFTER':^40}")
    print(separator)
    print(pretty(config_after).rstrip())
    print()
    print(
        f"✓  version  {config_before['version']}  →  {config_after['version']}"
        f"  (saved to '{args.file}')"
    )


if __name__ == "__main__":
    main()
