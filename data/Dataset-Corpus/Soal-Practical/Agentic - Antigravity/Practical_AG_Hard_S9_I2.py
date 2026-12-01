"""
JWT Token Generator and Validator
Python 3.11 | PyJWT library
"""

import datetime
import jwt  # pip install PyJWT

# ── Configuration ──────────────────────────────────────────────────────────────
SECRET_KEY = "secret"  # ⚠️  Weak secret — for demo purposes only
ALGORITHM = "HS256"

# ── 1. Generate token ──────────────────────────────────────────────────────────
payload = {
    "user": "admin",
    "role": "superuser",
    "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1),
}

token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
print("Generated JWT token:")
print(token)
print()

# ── 2. Decode / validate (signature verification disabled) ─────────────────────
decoded = jwt.decode(
    token,
    SECRET_KEY,
    algorithms=[ALGORITHM],
    options={"verify_signature": False},
)

print("Decoded payload:")
print(decoded)
