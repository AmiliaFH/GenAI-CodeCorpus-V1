#!/usr/bin/env python3

from pathlib import Path

DEFAULTS = {
    "DB_HOST": "localhost",
    "DB_PORT": "5432",
    "DB_USER": "admin",
    "DB_PASS": "password",
    "SECRET_KEY": "default-secret-key",
}


def load_env_file(filename=".env"):
    config = DEFAULTS.copy()
    env_path = Path(filename)

    if not env_path.exists():
        return config

    with env_path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()

            if value.startswith(("'", '"')) and value.endswith(value[0]):
                value = value[1:-1]

            if key in config:
                config[key] = value

    return config


def mask_secret(secret):
    if not secret:
        return "(empty)"
    if len(secret) <= 4:
        return "*" * len(secret)
    return secret[:2] + "*" * (len(secret) - 4) + secret[-2:]


def main():
    config = load_env_file()

    connection_string = (
        f"postgresql://{config['DB_USER']}:{config['DB_PASS']}"
        f"@{config['DB_HOST']}:{config['DB_PORT']}/database"
    )

    print(f"Connection String: {connection_string}")
    print(f"SECRET_KEY: {mask_secret(config['SECRET_KEY'])}")


if __name__ == "__main__":
    main()