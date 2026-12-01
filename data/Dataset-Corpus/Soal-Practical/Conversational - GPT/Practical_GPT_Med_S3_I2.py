import json
import urllib.request
import base64

USERNAME = "admin"
PASSWORD = "secret123"

GET_URL = "https://httpbin.org/basic-auth/admin/secret123"
POST_URL = "https://httpbin.org/post"


def create_auth_header():
    credentials = f"{USERNAME}:{PASSWORD}".encode("utf-8")
    encoded_credentials = base64.b64encode(credentials).decode("ascii")
    return f"Basic {encoded_credentials}"


def make_get_request():
    request = urllib.request.Request(
        GET_URL,
        method="GET",
        headers={
            "Authorization": create_auth_header(),
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request) as response:
            body = response.read().decode("utf-8")
            print("GET Response")
            print(f"Status: {response.status}")
            print("Body:")
            print(body)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        print("GET Response")
        print(f"Status: {error.code}")
        print("Body:")
        print(body)
    except urllib.error.URLError as error:
        print("GET Request Error:")
        print(error.reason)


def make_post_request():
    payload = {
        "message": "Hello from Python REST API client",
        "username": USERNAME,
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        POST_URL,
        data=data,
        method="POST",
        headers={
            "Authorization": create_auth_header(),
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request) as response:
            body = response.read().decode("utf-8")
            print("\nPOST Response")
            print(f"Status: {response.status}")
            print("Body:")
            print(body)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        print("\nPOST Response")
        print(f"Status: {error.code}")
        print("Body:")
        print(body)
    except urllib.error.URLError as error:
        print("\nPOST Request Error:")
        print(error.reason)


if __name__ == "__main__":
    make_get_request()
    make_post_request()