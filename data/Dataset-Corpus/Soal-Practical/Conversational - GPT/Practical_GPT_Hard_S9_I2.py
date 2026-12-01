import jwt
from datetime import datetime, timedelta, timezone

SECRET = "secret"

payload = {
    "user": "admin",
    "role": "superuser",
    "exp": datetime.now(timezone.utc) + timedelta(hours=1),
}

token = jwt.encode(payload, SECRET, algorithm="HS256")

decoded_payload = jwt.decode(
    token,
    options={"verify_signature": False},
)

print("Generated token:")
print(token)
print("\nDecoded payload:")
print(decoded_payload)