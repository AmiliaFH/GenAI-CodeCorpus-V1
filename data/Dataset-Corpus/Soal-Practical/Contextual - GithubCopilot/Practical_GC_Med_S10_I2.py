import os
import pickle

CACHE_FILE = 'cache.pkl'


def load_cache():
    """Load the cache from disk if it exists."""
    if not os.path.exists(CACHE_FILE):
        return {}

    with open(CACHE_FILE, 'rb') as file:
        try:
            return pickle.load(file)
        except EOFError:
            return {}


def save_cache(cache):
    """Save the cache to disk."""
    with open(CACHE_FILE, 'wb') as file:
        pickle.dump(cache, file)


def set_cache(key, value):
    """Set a key/value pair and save it immediately."""
    cache = load_cache()
    cache[key] = value
    save_cache(cache)
    return cache


def get_cache(key, default=None):
    """Read a value from the cache."""
    cache = load_cache()
    return cache.get(key, default)


def delete_cache(key):
    """Delete a key from the cache and save the updated state."""
    cache = load_cache()
    if key in cache:
        del cache[key]
        save_cache(cache)
        return True
    return False


print('Initial cache:', load_cache())
set_cache('name', 'Alice')
print('After set:', load_cache())
print('Get name:', get_cache('name'))
delete_cache('name')
print('After delete:', load_cache())
