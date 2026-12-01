import yaml


CONFIG_FILE = "config.yaml"


def main():
    # Read the YAML configuration
    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        config = yaml.load(file)

    print("Before:")
    print(yaml.dump(config, sort_keys=False))

    # Increment the version field
    if "version" not in config:
        raise KeyError("The 'version' field is missing from config.yaml")

    config["version"] += 1

    # Write the modified configuration back
    with open(CONFIG_FILE, "w", encoding="utf-8") as file:
        yaml.dump(config, file, sort_keys=False)

    print("After:")
    print(yaml.dump(config, sort_keys=False))


if __name__ == "__main__":
    main()