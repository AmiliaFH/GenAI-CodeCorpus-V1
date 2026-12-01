#!/usr/bin/env python3

from pathlib import Path

DEFAULTS = {
    "DB_HOST": "localhost",
    "DB_PORT": "5432",
    "DB_USER": "admin",
    "DB_PASS": "password",
    "SECRET_KEY": "default-secret-key",
}

EXPECTED_KEYS = set(DEFAULTS)


def parse_env_file(filename=".env"):
    config = {}

    try:
        with Path(filename).open("r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if not line or line.startswith("#") or "=" not in line:
                    continue

                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()

                if key not in EXPECTED_KEYS:
                    continue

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


def mask_secret(secret):
    if not secret:
        return "(empty)"

    if len(secret) <= 4:
        return "*" * len(secret)

    return secret[:2] + "*" * (len(secret) - 4) + secret[-2:]


def main():
    config = DEFAULTS.copy()
    config.update(parse_env_file())

    connection_string = (
        f"postgresql://{config['DB_USER']}:{config['DB_PASS']}"
        f"@{config['DB_HOST']}:{config['DB_PORT']}/database"
    )

    print("Connection String:")
    print(connection_string)

    print("\nMasked SECRET_KEY:")
    print(mask_secret(config["SECRET_KEY"]))


if __name__ == "__main__":
    main()