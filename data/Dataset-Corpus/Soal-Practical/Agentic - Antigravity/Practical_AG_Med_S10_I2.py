"""
Key-Value Cache with Pickle-Based File Persistence (Python 3.11)
Stores data in 'cache.pkl', auto-loads on startup, and saves after every mutation.
"""

import pickle
from pathlib import Path


CACHE_FILE = Path("cache.pkl")


class PersistentCache:
    """A simple key-value cache backed by a pickle file."""

    def __init__(self, filepath: Path = CACHE_FILE) -> None:
        self._filepath = filepath
        self._store: dict = self._load()
        print(f"[init] Cache loaded from '{self._filepath}' → {self._store}\n")

    # ------------------------------------------------------------------ #
    # Private helpers                                                       #
    # ------------------------------------------------------------------ #

    def _load(self) -> dict:
        """Load the cache from disk, returning an empty dict if absent."""
        if self._filepath.exists():
            with self._filepath.open("rb") as fh:
                return pickle.load(fh)
        return {}

    def _save(self) -> None:
        """Persist the current in-memory store to disk."""
        with self._filepath.open("wb") as fh:
            pickle.dump(self._store, fh, protocol=pickle.HIGHEST_PROTOCOL)

    # ------------------------------------------------------------------ #
    # Public API                                                            #
    # ------------------------------------------------------------------ #

    def set(self, key: str, value) -> None:
        """Insert or update *key* with *value*, then save."""
        self._store[key] = value
        self._save()
        print(f"[set]    {key!r} = {value!r}")
        self._print_state()

    def get(self, key: str, default=None):
        """Return the value for *key*, or *default* if not found."""
        value = self._store.get(key, default)
        print(f"[get]    {key!r} → {value!r}")
        return value

    def delete(self, key: str) -> bool:
        """Remove *key* from the cache. Returns True if the key existed."""
        existed = key in self._store
        if existed:
            del self._store[key]
            self._save()
            print(f"[delete] {key!r} removed")
        else:
            print(f"[delete] {key!r} not found — nothing to remove")
        self._print_state()
        return existed

    def _print_state(self) -> None:
        print(f"         cache state → {self._store}\n")


# ---------------------------------------------------------------------- #
# Demonstration                                                            #
# ---------------------------------------------------------------------- #

def main() -> None:
    cache = PersistentCache()

    # --- set operations ---
    cache.set("username", "alice")
    cache.set("score", 42)
    cache.set("active", True)
    cache.set("tags", ["python", "cache", "pickle"])

    # --- get operations ---
    cache.get("username")
    cache.get("score")
    cache.get("missing_key")          # key that does not exist

    # --- delete operations ---
    cache.delete("active")            # exists → removed
    cache.delete("nonexistent_key")   # does not exist

    # --- overwrite an existing key ---
    cache.set("score", 99)

    # --- final read ---
    print("=== Final values ===")
    cache.get("username")
    cache.get("score")
    cache.get("tags")

    print(f"\nPersisted to '{CACHE_FILE.resolve()}'")


if __name__ == "__main__":
    main()
