"""
config_loader.py — Python 3.11
Reads DB and secret configuration from a .env file (no third-party libs).
Falls back to hardcoded defaults for any missing key.
"""

from __future__ import annotations

import os
import re
from pathlib import Path


# ── Hardcoded defaults ────────────────────────────────────────────────────────

DEFAULTS: dict[str, str] = {
    "DB_HOST":    "localhost",
    "DB_PORT":    "5432",
    "DB_USER":    "admin",
    "DB_PASS":    "password",
    "SECRET_KEY": "changeme-insecure-default-key",
}

KEYS_OF_INTEREST = list(DEFAULTS)


# ── .env parser ───────────────────────────────────────────────────────────────

def parse_env_file(path: str | os.PathLike) -> dict[str, str]:
    """
    Parse a .env file and return its key/value pairs.

    Handles:
      • Blank lines and comment-only lines (# …)
      • Optional 'export' prefix
      • Quoted values: single ('…') and double ("…") — strips outer quotes
      • Inline comments outside quoted strings
      • Escape sequence \\n inside double-quoted values → newline
    """
    env: dict[str, str] = {}
    env_path = Path(path)

    if not env_path.is_file():
        print(f"[warn] .env file not found at '{env_path}' — using defaults only.")
        return env

    with env_path.open(encoding="utf-8") as fh:
        for lineno, raw_line in enumerate(fh, start=1):
            line = raw_line.rstrip("\n")

            # Strip leading whitespace; skip blanks and comment lines
            stripped = line.lstrip()
            if not stripped or stripped.startswith("#"):
                continue

            # Optional 'export' prefix (e.g. bash-style)
            if stripped.startswith("export "):
                stripped = stripped[len("export "):]

            # Must contain '='
            if "=" not in stripped:
                print(f"[warn] line {lineno}: no '=' found — skipped: {line!r}")
                continue

            key, _, raw_value = stripped.partition("=")
            key = key.strip()

            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
                print(f"[warn] line {lineno}: invalid key name {key!r} — skipped.")
                continue

            value = _parse_value(raw_value)
            env[key] = value

    return env


def _parse_value(raw: str) -> str:
    """Return the parsed scalar value from the right-hand side of a .env line."""
    # Single-quoted: no interpolation, no inline comment allowed inside
    if raw.startswith("'"):
        end = raw.find("'", 1)
        return raw[1:end] if end != -1 else raw[1:]

    # Double-quoted: honour \\n escape; strip inline comment outside quotes
    if raw.startswith('"'):
        end = raw.find('"', 1)
        inner = raw[1:end] if end != -1 else raw[1:]
        return inner.replace("\\n", "\n")

    # Unquoted: strip inline comment (first unescaped '#' preceded by whitespace)
    value, _, _ = raw.partition(" #")
    return value.strip()


# ── Config loader ─────────────────────────────────────────────────────────────

def load_config(env_file: str = ".env") -> dict[str, str]:
    """
    Merge .env file values over hardcoded defaults.
    Returns only the keys defined in KEYS_OF_INTEREST.
    """
    file_values = parse_env_file(env_file)

    config: dict[str, str] = {}
    for key in KEYS_OF_INTEREST:
        if key in file_values:
            config[key] = file_values[key]
            source = "env file"
        else:
            config[key] = DEFAULTS[key]
            source = "default"
        print(f"  {key:<12} loaded from {source}")

    return config


# ── Output helpers ────────────────────────────────────────────────────────────

def build_connection_string(cfg: dict[str, str]) -> str:
    return (
        f"postgresql://{cfg['DB_USER']}:{cfg['DB_PASS']}"
        f"@{cfg['DB_HOST']}:{cfg['DB_PORT']}/mydb"
    )


def mask_secret(secret: str, visible: int = 4) -> str:
    """Show only the first `visible` characters; mask the rest with '*'."""
    if len(secret) <= visible:
        return "*" * len(secret)
    return secret[:visible] + "*" * (len(secret) - visible)


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    env_file = Path(__file__).parent / ".env"

    print("=" * 55)
    print(f"Loading config from: {env_file}")
    print("=" * 55)

    config = load_config(str(env_file))

    conn_str = build_connection_string(config)
    masked   = mask_secret(config["SECRET_KEY"])

    print()
    print("─" * 55)
    print(f"Connection string : {conn_str}")
    print(f"SECRET_KEY (masked): {masked}")
    print("─" * 55)


if __name__ == "__main__":
    main()
