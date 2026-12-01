#!/usr/bin/env python3
"""
read_config.py — Reads configuration from a .env file without third-party libraries.

Usage:
    python read_config.py [path/to/.env]   # defaults to ./.env

.env format supported:
    KEY=value
    KEY="quoted value"
    KEY='single quoted'
    # comment lines and blank lines are ignored
    export KEY=value        # optional 'export' prefix is stripped
"""

import sys
import os
from pathlib import Path


# ---------------------------------------------------------------------------
# Defaults — used as fallback when a key is absent from the .env file
# ---------------------------------------------------------------------------
DEFAULTS: dict[str, str] = {
    "DB_HOST":    "localhost",
    "DB_PORT":    "5432",
    "DB_USER":    "admin",
    "DB_PASS":    "changeme",
    "SECRET_KEY": "insecure-default-secret",
}

REQUIRED_KEYS = list(DEFAULTS.keys())


# ---------------------------------------------------------------------------
# .env parser
# ---------------------------------------------------------------------------
def parse_env_file(path: Path) -> dict[str, str]:
    """Parse a .env file and return a dict of key-value pairs.

    Rules:
    - Lines starting with '#' (after stripping) are comments → skipped.
    - Blank lines are skipped.
    - Optional leading 'export ' keyword is stripped.
    - Values may be quoted with single or double quotes; surrounding quotes
      are removed and escape sequences inside double-quoted values are
      processed (\n, \t, \\, \").
    - Inline comments (bare # after an unquoted value) are stripped.
    """
    env: dict[str, str] = {}

    if not path.exists():
        return env

    with path.open(encoding="utf-8") as fh:
        for lineno, raw_line in enumerate(fh, start=1):
            line = raw_line.rstrip("\n\r")

            # Skip blank lines and comment lines
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            # Strip optional 'export ' prefix
            if stripped.startswith("export "):
                stripped = stripped[len("export "):].lstrip()

            # Split on the first '='
            if "=" not in stripped:
                print(f"[WARN] .env line {lineno}: no '=' found, skipping: {line!r}",
                      file=sys.stderr)
                continue

            key, _, raw_value = stripped.partition("=")
            key = key.strip()

            if not key:
                print(f"[WARN] .env line {lineno}: empty key, skipping.",
                      file=sys.stderr)
                continue

            value = _parse_value(raw_value)
            env[key] = value

    return env


def _parse_value(raw: str) -> str:
    """Extract and clean a value token from the right-hand side of KEY=value."""
    raw = raw.strip()

    # Double-quoted value
    if raw.startswith('"') and raw.endswith('"') and len(raw) >= 2:
        inner = raw[1:-1]
        # Process common escape sequences
        inner = (inner
                 .replace('\\"', '"')
                 .replace("\\n", "\n")
                 .replace("\\t", "\t")
                 .replace("\\\\", "\\"))
        return inner

    # Single-quoted value (no escape processing — POSIX behaviour)
    if raw.startswith("'") and raw.endswith("'") and len(raw) >= 2:
        return raw[1:-1]

    # Unquoted value: strip inline comment and surrounding whitespace
    if "#" in raw:
        raw = raw[:raw.index("#")]
    return raw.strip()


# ---------------------------------------------------------------------------
# Config loader
# ---------------------------------------------------------------------------
def load_config(env_path: Path) -> dict[str, str]:
    """Load config: .env values override defaults; missing keys use defaults."""
    file_values = parse_env_file(env_path)

    config: dict[str, str] = {}
    for key in REQUIRED_KEYS:
        if key in file_values:
            config[key] = file_values[key]
        else:
            config[key] = DEFAULTS[key]
            if env_path.exists():
                print(f"[INFO] '{key}' not found in .env — using default.", file=sys.stderr)

    return config


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def mask_secret(secret: str, visible: int = 4) -> str:
    """Return the secret with all but the last `visible` characters masked."""
    if len(secret) <= visible:
        return "*" * len(secret)
    return "*" * (len(secret) - visible) + secret[-visible:]


def build_connection_string(cfg: dict[str, str]) -> str:
    """Build a PostgreSQL-style DSN from config values."""
    return (
        f"postgresql://{cfg['DB_USER']}:{cfg['DB_PASS']}"
        f"@{cfg['DB_HOST']}:{cfg['DB_PORT']}/mydb"
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> None:
    # Allow an optional path argument; default to '.env' beside this script
    if len(sys.argv) > 1:
        env_path = Path(sys.argv[1])
    else:
        env_path = Path(__file__).parent / ".env"

    print(f"Loading config from: {env_path.resolve()}")
    if not env_path.exists():
        print("[WARN] .env file not found — all values will use hardcoded defaults.\n",
              file=sys.stderr)

    config = load_config(env_path)

    connection_string = build_connection_string(config)
    masked_secret     = mask_secret(config["SECRET_KEY"])

    # ── Output ──────────────────────────────────────────────────────────────
    separator = "─" * 55
    print(separator)
    print("  Configuration Summary")
    print(separator)
    print(f"  DB_HOST     : {config['DB_HOST']}")
    print(f"  DB_PORT     : {config['DB_PORT']}")
    print(f"  DB_USER     : {config['DB_USER']}")
    print(f"  DB_PASS     : {config['DB_PASS']}")
    print(f"  SECRET_KEY  : {masked_secret}")
    print(separator)
    print(f"  Connection  : {connection_string}")
    print(separator)


if __name__ == "__main__":
    main()
