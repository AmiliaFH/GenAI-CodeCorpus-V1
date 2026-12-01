#!/usr/bin/env python3.11
"""
REST API client using HTTP Basic Authentication.
Uses only the Python standard library.
"""

import json
import urllib.request
import urllib.error
from base64 import b64encode

# ── Credentials ────────────────────────────────────────────────────────────────
USERNAME = "admin"
PASSWORD = "secret123"

# ── Helpers ────────────────────────────────────────────────────────────────────

def build_auth_header(username: str, password: str) -> str:
    """Return an HTTP Basic Auth header value."""
    token = b64encode(f"{username}:{password}".encode()).decode()
    return f"Basic {token}"


def send_request(req: urllib.request.Request) -> tuple[int, dict]:
    """
    Execute *req*, handling HTTP and connection errors gracefully.
    Returns (status_code, response_body_as_dict).
    """
    try:
        with urllib.request.urlopen(req) as response:
            status = response.status
            body   = json.loads(response.read().decode())
    except urllib.error.HTTPError as exc:
        status  = exc.code
        raw     = exc.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            body = {"error": raw or "(empty body)"}
    except urllib.error.URLError as exc:
        status = 0
        body   = {"error": str(exc.reason)}
    return status, body


def pretty(label: str, status: int, body: dict) -> None:
    """Print a labelled, human-readable result block."""
    print(f"\n{'─' * 60}")
    print(f"  {label}")
    print(f"{'─' * 60}")
    print(f"  Status : {status}")
    print(f"  Body   :")
    print(json.dumps(body, indent=4))


# ── Shared header ───────────────────────────────────────────────────────────────
AUTH_HEADER = build_auth_header(USERNAME, PASSWORD)


# ── 1. GET — Basic-Auth endpoint ───────────────────────────────────────────────
def get_basic_auth() -> None:
    url = "https://httpbin.org/basic-auth/admin/secret123"
    req = urllib.request.Request(url, method="GET")
    req.add_header("Authorization", AUTH_HEADER)

    status, body = send_request(req)
    pretty("GET  https://httpbin.org/basic-auth/admin/secret123", status, body)


# ── 2. POST — JSON body ────────────────────────────────────────────────────────
def post_with_json() -> None:
    url     = "https://httpbin.org/post"
    payload = json.dumps({
        "user"   : USERNAME,
        "action" : "login",
        "meta"   : {"client": "stdlib-demo", "version": "1.0"},
    }).encode()

    req = urllib.request.Request(url, data=payload, method="POST")
    req.add_header("Authorization",  AUTH_HEADER)
    req.add_header("Content-Type",   "application/json")
    req.add_header("Accept",         "application/json")

    status, body = send_request(req)
    pretty("POST https://httpbin.org/post", status, body)


# ── Entry-point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("HTTP Basic-Auth REST client  (stdlib only)")
    get_basic_auth()
    post_with_json()
    print(f"\n{'─' * 60}\n  Done.\n{'─' * 60}\n")
