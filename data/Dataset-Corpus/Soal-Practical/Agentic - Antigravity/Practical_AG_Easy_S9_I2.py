"""
pickle_demo.py — Serialize and deserialize a Python object using pickle.
Requires Python 3.11+
"""

import pickle
from pathlib import Path
from datetime import datetime

# ── 1. Build a dictionary with at least 5 mixed-type key-value pairs ──────────
data = {
    "name":        "Alice",                          # str
    "age":         30,                               # int
    "scores":      [95.5, 87.0, 92.3],              # list[float]
    "is_active":   True,                             # bool
    "metadata":    {"role": "admin", "level": 3},   # dict
    "joined":      datetime(2021, 6, 15),            # datetime
    "preferences": ("dark_mode", "compact_view"),   # tuple
}

FILE = Path("data.pkl")

# ── 2. Serialize ──────────────────────────────────────────────────────────────
with FILE.open("wb") as f:
    pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)

print(f"✅  Serialized to '{FILE}' "
      f"({FILE.stat().st_size} bytes, protocol {pickle.HIGHEST_PROTOCOL})\n")

# ── 3. Deserialize ────────────────────────────────────────────────────────────
with FILE.open("rb") as f:
    loaded = pickle.load(f)

print("Deserialized object:")
for key, value in loaded.items():
    print(f"  {key!r:14} → {value!r}  ({type(value).__name__})")

# ── 4. Confirm round-trip ─────────────────────────────────────────────────────
assert loaded == data, "Round-trip FAILED: objects do not match!"
print("\n✅  Round-trip successful — original and loaded objects are identical.")
