"""
Key-Value Cache with Pickle-Based File Persistence
Python 3.11 — stores data in 'cache.pkl', survives restarts.
"""

import pickle
from pathlib import Path


CACHE_FILE = Path("cache.pkl")


class PersistentCache:
    """A simple key-value store backed by a pickle file."""

    def __init__(self, filepath: Path = CACHE_FILE) -> None:
        self._filepath = filepath
        self._data: dict = self._load()
        print(f"[init] Cache loaded from '{self._filepath}' — {len(self._data)} key(s) found.")

    # ------------------------------------------------------------------ #
    #  Persistence helpers                                                 #
    # ------------------------------------------------------------------ #

    def _load(self) -> dict:
        """Read the cache file; return an empty dict if it doesn't exist."""
        if self._filepath.exists():
            with self._filepath.open("rb") as fh:
                return pickle.load(fh)
        return {}

    def _save(self) -> None:
        """Flush the in-memory dict to disk atomically via a temp file."""
        tmp = self._filepath.with_suffix(".tmp")
        with tmp.open("wb") as fh:
            pickle.dump(self._data, fh, protocol=pickle.HIGHEST_PROTOCOL)
        tmp.replace(self._filepath)   # atomic on POSIX; best-effort on Windows

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def set(self, key: str, value) -> None:
        """Insert or overwrite *key* with *value*, then persist."""
        self._data[key] = value
        self._save()
        print(f"[set]  {key!r} = {value!r}")

    def get(self, key: str, default=None):
        """Return the value for *key*, or *default* if absent."""
        value = self._data.get(key, default)
        print(f"[get]  {key!r} → {value!r}")
        return value

    def delete(self, key: str) -> bool:
        """Remove *key* if present; return True on success, False if missing."""
        if key in self._data:
            del self._data[key]
            self._save()
            print(f"[del]  {key!r} removed.")
            return True
        print(f"[del]  {key!r} not found — nothing removed.")
        return False

    def state(self) -> dict:
        """Return a snapshot of the current cache contents."""
        return dict(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return f"PersistentCache({self._data!r})"


# ------------------------------------------------------------------ #
#  Demo                                                                #
# ------------------------------------------------------------------ #

def print_state(cache: PersistentCache, label: str) -> None:
    print(f"\n  ── Cache state after {label} ──")
    if cache.state():
        for k, v in cache.state().items():
            print(f"     {k!r}: {v!r}")
    else:
        print("     (empty)")
    print()


def main() -> None:
    print("=" * 52)
    print("  Persistent Key-Value Cache — demo")
    print("=" * 52, "\n")

    cache = PersistentCache()
    print_state(cache, "startup")

    # ── set operations ──────────────────────────────────────────────
    cache.set("username", "alice")
    cache.set("score", 42)
    cache.set("config", {"theme": "dark", "lang": "en"})
    print_state(cache, "three set() calls")

    # ── get operations ──────────────────────────────────────────────
    cache.get("username")
    cache.get("score")
    cache.get("missing_key", default="N/A")   # key absent → default
    print_state(cache, "three get() calls")

    # ── overwrite an existing key ────────────────────────────────────
    cache.set("score", 99)
    print_state(cache, "overwrite 'score'")

    # ── delete operations ────────────────────────────────────────────
    cache.delete("username")
    cache.delete("nonexistent")               # graceful no-op
    print_state(cache, "two delete() calls")

    print(f"Final cache has {len(cache)} key(s).")
    print(f"Data persisted in '{CACHE_FILE.resolve()}'")
    print("\nRe-run the script to see 'Cache loaded… 2 key(s) found.' on startup.\n")


if __name__ == "__main__":
    main()
