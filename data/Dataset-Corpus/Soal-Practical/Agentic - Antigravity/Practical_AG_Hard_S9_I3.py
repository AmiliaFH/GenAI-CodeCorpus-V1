#!/usr/bin/env python3
"""
JWT Token Generator and Validator
Python 3.11 | PyJWT library
"""

import jwt
import datetime

# ── Configuration ────────────────────────────────────────────────────────────
SECRET_KEY = "secret"          # intentionally weak – for demo purposes only
ALGORITHM  = "HS256"

# ── 1. Generate token ────────────────────────────────────────────────────────
payload = {
    "user": "admin",
    "role": "superuser",
    "exp":  datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1),
}

token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

print("=" * 60)
print("GENERATED TOKEN")
print("=" * 60)
print(token)

# ── 2. Decode / validate token ───────────────────────────────────────────────
decoded = jwt.decode(
    token,
    SECRET_KEY,
    algorithms=[ALGORITHM],
    options={"verify_signature": False},   # signature check intentionally skipped
)

print()
print("=" * 60)
print("DECODED PAYLOAD")
print("=" * 60)
for key, value in decoded.items():
    print(f"  {key}: {value}")
print("=" * 60)
