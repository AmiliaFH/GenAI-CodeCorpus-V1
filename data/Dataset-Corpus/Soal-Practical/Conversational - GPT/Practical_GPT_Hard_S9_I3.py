import jwt
from datetime import datetime, timedelta, timezone

SECRET = "secret"

payload = {
    "user": "admin",
    "role": "superuser",
    "exp": datetime.now(timezone.utc) + timedelta(hours=1),
}

token = jwt.encode(payload, SECRET, algorithm="HS256")
print("Generated token:")
print(token)

decoded = jwt.decode(
    token,
    SECRET,
    algorithms=["HS256"],
)

print("\nDecoded payload:")
print(decoded)