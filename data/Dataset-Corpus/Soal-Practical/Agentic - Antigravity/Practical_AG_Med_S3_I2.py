"""
REST API client using HTTP Basic Authentication.
Python 3.11 | Standard library only
"""

import base64
import json
import urllib.error
import urllib.request


# ── Credentials ──────────────────────────────────────────────────────────────
USERNAME = "admin"
PASSWORD = "secret123"


def _auth_header(username: str, password: str) -> str:
    """Return a properly encoded Basic-Auth header value."""
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return f"Basic {token}"


def get_with_basic_auth(url: str, username: str, password: str) -> None:
    """Perform a GET request protected by HTTP Basic Authentication."""
    print(f"\n{'─' * 55}")
    print(f"GET  {url}")
    print("─" * 55)

    req = urllib.request.Request(
        url,
        method="GET",
        headers={"Authorization": _auth_header(username, password)},
    )

    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            body   = json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        status = exc.code
        body   = exc.read().decode()

    print(f"Status : {status}")
    print(f"Body   : {json.dumps(body, indent=2)}")


def post_with_basic_auth(
    url: str,
    username: str,
    password: str,
    payload: dict,
) -> None:
    """Perform a POST request with a JSON body and HTTP Basic Authentication."""
    print(f"\n{'─' * 55}")
    print(f"POST {url}")
    print("─" * 55)

    data = json.dumps(payload).encode()

    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Authorization": _auth_header(username, password),
            "Content-Type":  "application/json",
        },
    )

    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            body   = json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        status = exc.code
        body   = exc.read().decode()

    print(f"Status : {status}")
    print(f"Body   : {json.dumps(body, indent=2)}")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # 1. GET – endpoint validates the supplied credentials
    get_with_basic_auth(
        url      = "https://httpbin.org/basic-auth/admin/secret123",
        username = USERNAME,
        password = PASSWORD,
    )

    # 2. POST – send a JSON body; httpbin echoes everything back
    post_with_basic_auth(
        url      = "https://httpbin.org/post",
        username = USERNAME,
        password = PASSWORD,
        payload  = {
            "user":    USERNAME,
            "action":  "login",
            "details": {"role": "administrator", "active": True},
        },
    )
