import os
import pickle

CACHE_FILE = "cache.pkl"


class KeyValueCache:
    def __init__(self):
        self.cache = self._load()

    def _load(self):
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, "rb") as file:
                    return pickle.load(file)
            except (pickle.PickleError, EOFError, OSError):
                return {}
        return {}

    def _save(self):
        with open(CACHE_FILE, "wb") as file:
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


def main():
    cache = KeyValueCache()

    print("Initial cache state:")
    print(cache.cache)

    print("\nSetting a value:")
    cache.set("name", "Alice")
    print(cache.cache)

    print("\nGetting a value:")
    value = cache.get("name")
    print(f"Retrieved value: {value}")
    print(cache.cache)

    print("\nDeleting a value:")
    cache.delete("name")
    print(cache.cache)


if __name__ == "__main__":
    main()