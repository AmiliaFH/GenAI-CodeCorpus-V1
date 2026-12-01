import yaml

_original_load = yaml.load


def _compat_load(stream, Loader=None, *args, **kwargs):
    if Loader is None:
        Loader = yaml.SafeLoader
    return _original_load(stream, Loader=Loader, *args, **kwargs)


yaml.load = _compat_load

with open('config.yaml', 'r', encoding='utf-8') as file:
    config = yaml.load(file)
    print('Before:', config)

    config['version'] = config.get('version', 0) + 1

with open('config.yaml', 'w', encoding='utf-8') as file:
    yaml.dump(config, file, sort_keys=False)
    print('After:', config)
