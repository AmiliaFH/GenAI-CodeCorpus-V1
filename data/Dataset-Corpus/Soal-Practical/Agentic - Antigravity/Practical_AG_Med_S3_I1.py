"""
REST API client using HTTP Basic Authentication.
Python 3.11 — standard library only.
"""

import base64
import json
import urllib.error
import urllib.request


# ── Credentials ───────────────────────────────────────────────────────────────

USERNAME = "admin"
PASSWORD = "secret123"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _basic_auth_header(username: str, password: str) -> str:
    """Return a properly encoded Basic Auth header value."""
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return f"Basic {token}"


def _print_response(label: str, status: int, body: str) -> None:
    """Pretty-print a labelled response block."""
    print(f"\n{'─' * 60}")
    print(f"  {label}")
    print(f"{'─' * 60}")
    print(f"  Status : {status}")
    print(f"  Body   :")
    # Pretty-print JSON when possible, otherwise raw text
    try:
        parsed = json.loads(body)
        print(json.dumps(parsed, indent=4))
    except json.JSONDecodeError:
        print(body)


# ── Requests ──────────────────────────────────────────────────────────────────

def get_with_basic_auth(url: str, username: str, password: str) -> None:
    """GET request authenticated with HTTP Basic Auth."""
    req = urllib.request.Request(url, method="GET")
    req.add_header("Authorization", _basic_auth_header(username, password))
    req.add_header("Accept", "application/json")

    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            body   = resp.read().decode()
    except urllib.error.HTTPError as exc:
        status = exc.code
        body   = exc.read().decode()

    _print_response("GET  " + url, status, body)


def post_with_basic_auth(
    url: str,
    username: str,
    password: str,
    payload: dict,
) -> None:
    """POST request authenticated with HTTP Basic Auth, body sent as JSON."""
    data = json.dumps(payload).encode()

    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", _basic_auth_header(username, password))
    req.add_header("Content-Type",  "application/json")
    req.add_header("Accept",        "application/json")

    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            body   = resp.read().decode()
    except urllib.error.HTTPError as exc:
        status = exc.code
        body   = exc.read().decode()

    _print_response("POST " + url, status, body)


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    # 1. GET — endpoint that validates Basic Auth credentials
    get_with_basic_auth(
        url      = "https://httpbin.org/basic-auth/admin/secret123",
        username = USERNAME,
        password = PASSWORD,
    )

    # 2. POST — general echo endpoint with a JSON body
    post_with_basic_auth(
        url      = "https://httpbin.org/post",
        username = USERNAME,
        password = PASSWORD,
        payload  = {
            "user":    USERNAME,
            "message": "Hello from Basic Auth client",
            "version": "Python 3.11",
        },
    )


if __name__ == "__main__":
    main()
