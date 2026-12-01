"""
Key-Value Cache with Pickle-Based File Persistence
Python 3.11+
"""

import pickle
from pathlib import Path


CACHE_FILE = Path("cache.pkl")


class PersistentCache:
    """A simple key-value cache backed by a pickle file."""

    def __init__(self, filepath: Path = CACHE_FILE) -> None:
        self._filepath = filepath
        self._data: dict = self._load()

    # ------------------------------------------------------------------ #
    # Private helpers                                                       #
    # ------------------------------------------------------------------ #

    def _load(self) -> dict:
        """Load cache from disk, or return an empty dict if none exists."""
        if self._filepath.exists():
            with self._filepath.open("rb") as fh:
                data = pickle.load(fh)
            print(f"[cache] Loaded {len(data)} item(s) from '{self._filepath}'.")
            return data
        print(f"[cache] No existing cache found — starting fresh.")
        return {}

    def _save(self) -> None:
        """Persist the current cache state to disk."""
        with self._filepath.open("wb") as fh:
            pickle.dump(self._data, fh, protocol=pickle.HIGHEST_PROTOCOL)

    # ------------------------------------------------------------------ #
    # Public API                                                            #
    # ------------------------------------------------------------------ #

    def set(self, key, value) -> None:
        """Insert or update *key* with *value*, then persist."""
        self._data[key] = value
        self._save()
        print(f"[cache] SET  {key!r} = {value!r}")

    def get(self, key, default=None):
        """Return the value for *key*, or *default* if not found."""
        value = self._data.get(key, default)
        found = key in self._data
        print(f"[cache] GET  {key!r} -> {value!r}  ({'hit' if found else 'miss'})")
        return value

    def delete(self, key) -> bool:
        """Remove *key* from the cache and persist. Returns True if removed."""
        if key in self._data:
            del self._data[key]
            self._save()
            print(f"[cache] DEL  {key!r}  (removed)")
            return True
        print(f"[cache] DEL  {key!r}  (key not found, nothing to remove)")
        return False

    def state(self) -> dict:
        """Return a shallow copy of the current cache contents."""
        return dict(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return f"PersistentCache(file={self._filepath!r}, items={len(self)})"


# ------------------------------------------------------------------ #
# Demo                                                                 #
# ------------------------------------------------------------------ #

def print_state(cache: PersistentCache, label: str = "") -> None:
    header = f"  Cache state{' — ' + label if label else ''}:"
    print(header)
    if not cache.state():
        print("    (empty)")
    else:
        for k, v in cache.state().items():
            print(f"    {k!r}: {v!r}")
    print()


def main() -> None:
    print("=" * 50)
    print("  Persistent Key-Value Cache Demo")
    print("=" * 50, "\n")

    cache = PersistentCache()
    print()

    # ── SET ──────────────────────────────────────────────────────────── #
    print("── SET operations ──────────────────────────────")
    cache.set("username", "alice")
    cache.set("score", 42)
    cache.set("tags", ["python", "cache", "pickle"])
    cache.set("config", {"debug": True, "version": "1.0"})
    print_state(cache, "after SET operations")

    # ── GET ──────────────────────────────────────────────────────────── #
    print("── GET operations ──────────────────────────────")
    cache.get("username")
    cache.get("score")
    cache.get("tags")
    cache.get("missing_key")          # cache miss with default None
    cache.get("missing_key", "N/A")   # cache miss with explicit default
    print()

    # ── UPDATE (SET on existing key) ─────────────────────────────────── #
    print("── UPDATE existing key ─────────────────────────")
    cache.set("score", 100)           # overwrite
    print_state(cache, "after UPDATE")

    # ── DELETE ───────────────────────────────────────────────────────── #
    print("── DELETE operations ───────────────────────────")
    cache.delete("tags")              # exists  → removed
    cache.delete("nonexistent")       # missing → no-op
    print_state(cache, "after DELETE operations")

    # ── Persistence round-trip ────────────────────────────────────────── #
    print("── Persistence round-trip ──────────────────────")
    print("  Re-loading cache from disk …\n")
    reloaded = PersistentCache()
    print()
    print_state(reloaded, "reloaded from disk")

    print("=" * 50)
    print("  Demo complete.")
    print("=" * 50)


if __name__ == "__main__":
    main()
