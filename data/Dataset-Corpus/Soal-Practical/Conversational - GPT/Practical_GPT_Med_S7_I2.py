import yaml

CONFIG_FILE = "config.yaml"

with open(CONFIG_FILE, "r", encoding="utf-8") as file:
    config = yaml.load(file)

print("Before:")
print(config)

config["version"] += 1

with open(CONFIG_FILE, "w", encoding="utf-8") as file:
    yaml.dump(config, file, default_flow_style=False)

print("\nAfter:")
print(config)