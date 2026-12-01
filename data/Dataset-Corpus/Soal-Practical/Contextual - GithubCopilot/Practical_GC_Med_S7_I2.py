import yaml

_original_load = yaml.load

def _compat_load(stream, *args, **kwargs):
    if not args and "Loader" not in kwargs:
        return yaml.full_load(stream)
    return _original_load(stream, *args, **kwargs)


yaml.load = _compat_load

with open("config.yaml", "r") as file:
    config = yaml.load(file)
    print("Before:", config)
    config["version"] = config.get("version", 0) + 1

with open("config.yaml", "w") as file:
    yaml.dump(config, file)

print("After:", config)
