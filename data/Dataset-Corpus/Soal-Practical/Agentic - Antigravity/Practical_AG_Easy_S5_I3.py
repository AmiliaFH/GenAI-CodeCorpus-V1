"""
config_loader.py — Reads configuration from a .env file without third-party libraries.

Usage:
    python config_loader.py [path/to/.env]   (defaults to .env in CWD)
"""

import sys
from pathlib import Path


# ── Hardcoded defaults ────────────────────────────────────────────────────────
DEFAULTS: dict[str, str] = {
    "DB_HOST":    "localhost",
    "DB_PORT":    "5432",
    "DB_USER":    "admin",
    "DB_PASS":    "password",
    "SECRET_KEY": "changeme-default-secret",
}

REQUIRED_KEYS = list(DEFAULTS.keys())


# ── .env parser ───────────────────────────────────────────────────────────────
def parse_env_file(path: Path) -> dict[str, str]:
    """
    Parse a .env file and return a dict of key→value pairs.

    Handles:
      - Blank lines and comment lines (# ...)
      - Optional 'export' prefix
      - Single-quoted, double-quoted, and bare values
      - Inline comments on bare values  (KEY=value  # comment)
      - Escaped characters inside double-quoted values (\\n, \\t, \\\\, \\")
    """
    env: dict[str, str] = {}

    if not path.exists():
        print(f"[warning] .env file not found at '{path}' — using defaults only.")
        return env

    with path.open(encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, start=1):
            line = raw.rstrip("\n")

            # Skip blank lines and pure comment lines
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            # Strip optional 'export ' prefix
            if stripped.startswith("export "):
                stripped = stripped[len("export "):].lstrip()

            # Split on the first '='
            if "=" not in stripped:
                print(f"[warning] line {lineno}: no '=' found — skipped: {line!r}")
                continue

            key, _, raw_value = stripped.partition("=")
            key = key.strip()

            if not key:
                print(f"[warning] line {lineno}: empty key — skipped.")
                continue

            value = _parse_value(raw_value)
            env[key] = value

    return env


def _parse_value(raw: str) -> str:
    """Extract a clean value from the right-hand side of a KEY=VALUE pair."""
    # Single-quoted: value is taken literally, no escape processing
    if raw.startswith("'"):
        end = raw.find("'", 1)
        return raw[1:end] if end != -1 else raw[1:]

    # Double-quoted: process common escape sequences
    if raw.startswith('"'):
        end = raw.find('"', 1)
        inner = raw[1:end] if end != -1 else raw[1:]
        return (
            inner
            .replace("\\n", "\n")
            .replace("\\t", "\t")
            .replace("\\\\", "\\")
            .replace('\\"', '"')
        )

    # Bare value: strip trailing inline comment and whitespace
    if "#" in raw:
        raw = raw[: raw.index("#")]
    return raw.strip()


# ── Config builder ────────────────────────────────────────────────────────────
def load_config(env_path: Path) -> dict[str, str]:
    """Merge parsed .env values over hardcoded defaults."""
    file_env = parse_env_file(env_path)
    config: dict[str, str] = {}

    for key in REQUIRED_KEYS:
        if key in file_env:
            config[key] = file_env[key]
            source = f"from .env ({env_path.name})"
        else:
            config[key] = DEFAULTS[key]
            source = "default"
        print(f"  {key:<12} → {source}")

    return config


# ── Output helpers ────────────────────────────────────────────────────────────
def build_connection_string(cfg: dict[str, str]) -> str:
    return (
        f"postgresql://{cfg['DB_USER']}:{cfg['DB_PASS']}"
        f"@{cfg['DB_HOST']}:{cfg['DB_PORT']}/appdb"
    )


def mask_secret(secret: str, visible: int = 4) -> str:
    """Show only the first `visible` characters; mask the rest with '*'."""
    if len(secret) <= visible:
        return "*" * len(secret)
    return secret[:visible] + "*" * (len(secret) - visible)


# ── Entry point ───────────────────────────────────────────────────────────────
def main() -> None:
    env_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".env")

    print(f"\n{'─'*50}")
    print(f"  Loading config from: {env_path.resolve()}")
    print(f"{'─'*50}")

    config = load_config(env_path)

    conn_str = build_connection_string(config)
    masked   = mask_secret(config["SECRET_KEY"])

    print(f"\n{'─'*50}")
    print(f"  Connection string : {conn_str}")
    print(f"  SECRET_KEY        : {masked}")
    print(f"{'─'*50}\n")


if __name__ == "__main__":
    main()
