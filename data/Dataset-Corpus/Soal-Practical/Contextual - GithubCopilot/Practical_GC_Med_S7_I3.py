import yaml

_original_yaml_load = yaml.load


def _compat_yaml_load(stream, Loader=None, *args, **kwargs):
    if Loader is None:
        Loader = yaml.FullLoader
    return _original_yaml_load(stream, Loader=Loader, *args, **kwargs)


yaml.load = _compat_yaml_load

with open("config.yaml", "r") as file:
    config = yaml.load(file)

print("Before:", config)

config["version"] = config.get("version", 0) + 1

with open("config.yaml", "w") as file:
    yaml.dump(config, file)

print("After:", config)
