"""
Pickle Serialization & Deserialization Demo — Python 3.11
Writes a mixed-type dictionary to 'data.pkl', reloads it, and
confirms the round-trip was successful.
"""

import pickle
import pathlib

# ── 1. Build a dictionary with 5+ mixed-type key-value pairs ──────────────────
original: dict = {
    "name":       "Alice",                          # str
    "age":        30,                               # int
    "scores":     [95.5, 88.0, 72.3],              # list[float]
    "is_active":  True,                             # bool
    "metadata":   {"role": "admin", "level": 3},   # nested dict
    "tag":        None,                             # NoneType
    (2024, 1, 1): "New Year's Day",                # tuple key → str value
}

PKL_PATH = pathlib.Path("data.pkl")

# ── 2. Serialize ──────────────────────────────────────────────────────────────
with PKL_PATH.open("wb") as fh:
    pickle.dump(original, fh, protocol=pickle.HIGHEST_PROTOCOL)

print(f"✔  Serialized to '{PKL_PATH}'  ({PKL_PATH.stat().st_size} bytes)\n")

# ── 3. Deserialize ────────────────────────────────────────────────────────────
with PKL_PATH.open("rb") as fh:
    loaded: dict = pickle.load(fh)

print("Deserialized object:")
for key, value in loaded.items():
    print(f"  {key!r:25} → {value!r}")

# ── 4. Confirm round-trip ─────────────────────────────────────────────────────
print()
if loaded == original:
    print("✔  Round-trip successful — original and loaded objects are identical.")
else:
    # Pinpoint any differences to aid debugging
    all_keys = original.keys() | loaded.keys()
    for k in all_keys:
        o_val, l_val = original.get(k), loaded.get(k)
        if o_val != l_val:
            print(f"  ✘  Mismatch on key {k!r}: {o_val!r} → {l_val!r}")
    raise AssertionError("Round-trip failed — objects differ.")
