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
            except (EOFError, pickle.PickleError, OSError):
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

    def state(self):
        return self.cache.copy()


if __name__ == "__main__":
    cache = FileCache()

    print("Initial cache state:")
    print(cache.state())

    cache.set("name", "Alice")
    print("\nAfter set('name', 'Alice'):")
    print(cache.state())

    cache.set("age", 25)
    print("\nAfter set('age', 25):")
    print(cache.state())

    value = cache.get("name")
    print("\nResult of get('name'):")
    print(value)
    print("Cache state after get:")
    print(cache.state())

    cache.delete("age")
    print("\nAfter delete('age'):")
    print(cache.state())