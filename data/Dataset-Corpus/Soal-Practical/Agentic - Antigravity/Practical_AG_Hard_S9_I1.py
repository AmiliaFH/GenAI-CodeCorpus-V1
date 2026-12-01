#!/usr/bin/env python3
"""
JWT Token Generator and Validator (Python 3.11)
Requires: pip install PyJWT
"""

import jwt
import datetime

# ── Configuration ──────────────────────────────────────────────────────────────
SECRET_KEY = "secret"                          # ⚠️  Weak secret — demo only
ALGORITHM  = "HS256"
PAYLOAD    = {
    "user": "admin",
    "role": "superuser",
    "exp":  datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=1),
}

# ── 1. Generate token ──────────────────────────────────────────────────────────
token = jwt.encode(PAYLOAD, SECRET_KEY, algorithm=ALGORITHM)
print("=" * 60)
print("Generated JWT Token:")
print(token)

# ── 2. Decode / validate (signature verification disabled) ─────────────────────
decoded = jwt.decode(
    token,
    SECRET_KEY,
    algorithms=[ALGORITHM],
    options={"verify_signature": False},
)
print("\nDecoded Payload:")
print(decoded)
print("=" * 60)
