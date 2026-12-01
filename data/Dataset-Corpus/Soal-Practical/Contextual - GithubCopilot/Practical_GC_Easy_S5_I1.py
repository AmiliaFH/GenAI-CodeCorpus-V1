import os

ENV_FILE = ".env"
DEFAULTS = {
    "DB_HOST": "localhost",
    "DB_PORT": "5432",
    "DB_USER": "admin",
    "DB_PASS": "password",
    "SECRET_KEY": "default-secret-key",
}


def load_env(path):
    values = {}

    if not os.path.exists(path):
        return values

    with open(path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            values[key] = value

    return values


def mask_secret(secret):
    if not secret:
        return "********"
    return "********"


def main():
    env_path = os.path.join(os.path.dirname(__file__), ENV_FILE)
    env_values = load_env(env_path)

    config = {key: env_values.get(key, default) for key, default in DEFAULTS.items()}

    connection_string = (
        f"postgresql://{config['DB_USER']}:{config['DB_PASS']}"
        f"@{config['DB_HOST']}:{config['DB_PORT']}"
    )

    print(f"Connection String: {connection_string}")
    print(f"SECRET_KEY: {mask_secret(config['SECRET_KEY'])}")


if __name__ == "__main__":
    main()
