"""
pickle_demo.py
Demonstrates serialization and deserialization of a Python object using pickle.
Requires Python 3.11+
"""

import pickle
from pathlib import Path
from datetime import datetime

# ── 1. Build a dictionary with at least 5 mixed-type key-value pairs ──────────
data = {
    "name":        "Alice",                          # str
    "age":         30,                               # int
    "scores":      [95.5, 88.0, 72.3],              # list[float]
    "active":      True,                             # bool
    "metadata":    {"joined": datetime(2021, 6, 1), # nested dict + datetime
                    "role":   "admin"},
    "lucky_nums":  (7, 13, 42),                     # tuple
    "balance":     1_234.56,                         # float
}

FILE = Path("data.pkl")

# ── 2. Serialize to data.pkl ──────────────────────────────────────────────────
with FILE.open("wb") as fh:
    pickle.dump(data, fh, protocol=pickle.HIGHEST_PROTOCOL)

print(f"✔  Serialized → {FILE} ({FILE.stat().st_size} bytes)\n")

# ── 3. Deserialize from data.pkl ──────────────────────────────────────────────
with FILE.open("rb") as fh:
    loaded = pickle.load(fh)

print("Deserialized object:")
for key, value in loaded.items():
    print(f"  {key!r:12s} → {value!r}  ({type(value).__name__})")

# ── 4. Confirm round-trip ─────────────────────────────────────────────────────
print()
if loaded == data:
    print("✔  Round-trip confirmed: original == deserialized")
else:
    raise AssertionError("✘  Round-trip FAILED: objects do not match")
