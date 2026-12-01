#!/usr/bin/env python3

import os

ENV_FILE = ".env"

DEFAULTS = {
    "DB_HOST": "localhost",
    "DB_PORT": "5432",
    "DB_USER": "admin",
    "DB_PASS": "password",
    "SECRET_KEY": "default-secret-key",
}


def load_env(filename):
    config = {}

    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if not line or line.startswith("#") or "=" not in line:
                    continue

                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()

                if (
                    len(value) >= 2
                    and value[0] == value[-1]
                    and value[0] in ('"', "'")
                ):
                    value = value[1:-1]

                config[key] = value

    except FileNotFoundError:
        pass

    return config


def get_config():
    env_values = load_env(ENV_FILE)

    config = {}
    for key, default in DEFAULTS.items():
        config[key] = env_values.get(key) or os.environ.get(key) or default

    return config


def mask_secret(secret):
    if not secret:
        return "(empty)"
    if len(secret) <= 4:
        return "*" * len(secret)
    return secret[:2] + "*" * (len(secret) - 4) + secret[-2:]


def main():
    config = get_config()

    connection_string = (
        f"postgresql://{config['DB_USER']}:{config['DB_PASS']}"
        f"@{config['DB_HOST']}:{config['DB_PORT']}/database"
    )

    print(f"Connection string: {connection_string}")
    print(f"SECRET_KEY: {mask_secret(config['SECRET_KEY'])}")


if __name__ == "__main__":
    main()