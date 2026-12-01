import os
import pickle

CACHE_FILE = "cache.pkl"


class FileCache:
    def __init__(self, filename=CACHE_FILE):
        self.filename = filename
        self.cache = self._load()

    def _load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "rb") as file:
                    data = pickle.load(file)
                    if isinstance(data, dict):
                        return data
            except (OSError, pickle.PickleError, EOFError):
                pass
        return {}

    def _save(self):
        with open(self.filename, "wb") as file:
            pickle.dump(self.cache, file)

    def set(self, key, value):
        self.cache[key] = value
        self._save()

    def get(self, key):
        return self.cache.get(key)

    def delete(self, key):
        if key in self.cache:
            del self.cache[key]
            self._save()


def print_cache_state(cache, operation):
    print(f"After {operation}:")
    print(cache.cache)
    print()


if __name__ == "__main__":
    cache = FileCache()

    cache.set("name", "Alice")
    print_cache_state(cache, "set('name', 'Alice')")

    value = cache.get("name")
    print(f"Get 'name': {value}")
    print_cache_state(cache, "get('name')")

    cache.delete("name")
    print_cache_state(cache, "delete('name')")