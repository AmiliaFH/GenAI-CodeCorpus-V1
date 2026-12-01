import os


def read_env_file(path=".env"):
    values = {}

    if not os.path.exists(path):
        return values

    with open(path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"\'')

    return values


DEFAULTS = {
    "DB_HOST": "localhost",
    "DB_PORT": "5432",
    "DB_USER": "app_user",
    "DB_PASS": "default_password",
    "SECRET_KEY": "default_secret_key",
}

config = read_env_file()

for key, default_value in DEFAULTS.items():
    config[key] = config.get(key, default_value)

secret_key = config["SECRET_KEY"]
masked_secret = "*" * max(len(secret_key), 8)
connection_string = (
    f"postgresql://{config['DB_USER']}:{config['DB_PASS']}"
    f"@{config['DB_HOST']}:{config['DB_PORT']}"
)

print(f"Connection string: {connection_string}")
print(f"SECRET_KEY: {masked_secret}")
