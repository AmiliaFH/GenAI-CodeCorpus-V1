import pickle
import os

CACHE_FILE = 'cache.pkl'


class FileCache:
    """File-based cache using pickle for persistence."""
    
    def __init__(self, filename=CACHE_FILE):
        self.filename = filename
        self.cache = self._load()
    
    def _load(self):
        """Load cache from pickle file if it exists."""
        if os.path.exists(self.filename):
            with open(self.filename, 'rb') as f:
                return pickle.load(f)
        return {}
    
    def _save(self):
        """Save cache to pickle file."""
        with open(self.filename, 'wb') as f:
            pickle.dump(self.cache, f)
    
    def set(self, key, value):
        """Set a key-value pair and save to disk."""
        self.cache[key] = value
        self._save()
        print(f"Set '{key}' = {value}")
    
    def get(self, key, default=None):
        """Get a value by key."""
        value = self.cache.get(key, default)
        print(f"Get '{key}' = {value}")
        return value
    
    def delete(self, key):
        """Delete a key and save to disk."""
        if key in self.cache:
            del self.cache[key]
            self._save()
            print(f"Deleted '{key}'")
        else:
            print(f"Key '{key}' not found")
    
    def show_state(self):
        """Print current cache state."""
        print(f"Cache state: {self.cache}")


# Demonstrate the cache operations
if __name__ == "__main__":
    # Create cache instance (loads existing cache.pkl if it exists)
    cache = FileCache()
    cache.show_state()
    
    # Set operations
    print("\n--- Setting values ---")
    cache.set("user:1", {"name": "Alice", "age": 30})
    cache.set("user:2", {"name": "Bob", "age": 25})
    cache.set("config", {"theme": "dark", "lang": "en"})
    cache.show_state()
    
    # Get operations
    print("\n--- Getting values ---")
    cache.get("user:1")
    cache.get("config")
    cache.get("nonexistent", "Not found")
    
    # Delete operations
    print("\n--- Deleting values ---")
    cache.delete("user:2")
    cache.delete("nonexistent")
    cache.show_state()
    
    # Verify persistence by showing final state
    print("\n--- Final state (persisted to cache.pkl) ---")
    cache.show_state()
