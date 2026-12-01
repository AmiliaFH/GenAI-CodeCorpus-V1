import os
import pickle

CACHE_FILE = 'cache.pkl'


def load_cache():
    """Load cache from disk if it exists."""
    if not os.path.exists(CACHE_FILE):
        return {}

    with open(CACHE_FILE, 'rb') as file:
        try:
            return pickle.load(file)
        except EOFError:
            return {}


def save_cache(cache):
    """Persist cache to disk."""
    with open(CACHE_FILE, 'wb') as file:
        pickle.dump(cache, file)


def set_cache(key, value):
    """Set a key/value pair and save immediately."""
    cache = load_cache()
    cache[key] = value
    save_cache(cache)
    return cache


def get_cache(key, default=None):
    """Get a value for a key from disk-backed cache."""
    cache = load_cache()
    return cache.get(key, default)


def delete_cache(key):
    """Delete a key and save immediately."""
    cache = load_cache()
    if key in cache:
        del cache[key]
        save_cache(cache)
        return True
    return False


print('Initial cache:', load_cache())

set_cache('user', 'Alice')
print('After set:', load_cache())
print('Get user:', get_cache('user'))

delete_cache('user')
print('After delete:', load_cache())
