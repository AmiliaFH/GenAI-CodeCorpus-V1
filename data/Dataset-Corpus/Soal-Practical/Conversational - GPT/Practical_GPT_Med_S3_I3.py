import json
import base64
import urllib.request
import urllib.error

username = "admin"
password = "secret123"

credentials = f"{username}:{password}"
encoded_credentials = base64.b64encode(credentials.encode("utf-8")).decode("ascii")

headers = {
    "Authorization": f"Basic {encoded_credentials}",
    "Accept": "application/json",
}

# GET request
get_url = "https://httpbin.org/basic-auth/admin/secret123"
get_request = urllib.request.Request(get_url, headers=headers, method="GET")

try:
    with urllib.request.urlopen(get_request) as response:
        body = response.read().decode("utf-8")
        print("GET Response")
        print(f"Status: {response.status}")
        print("Body:")
        print(body)
except urllib.error.HTTPError as error:
    body = error.read().decode("utf-8")
    print("GET Response")
    print(f"Status: {error.code}")
    print("Body:")
    print(body)
except urllib.error.URLError as error:
    print("GET request failed:", error.reason)


# POST request
post_url = "https://httpbin.org/post"
post_data = {
    "message": "Hello from Python",
    "client": "urllib.request",
}

post_body = json.dumps(post_data).encode("utf-8")

post_headers = {
    "Authorization": f"Basic {encoded_credentials}",
    "Accept": "application/json",
    "Content-Type": "application/json",
}

post_request = urllib.request.Request(
    post_url,
    data=post_body,
    headers=post_headers,
    method="POST",
)

try:
    with urllib.request.urlopen(post_request) as response:
        body = response.read().decode("utf-8")
        print("\nPOST Response")
        print(f"Status: {response.status}")
        print("Body:")
        print(body)
except urllib.error.HTTPError as error:
    body = error.read().decode("utf-8")
    print("\nPOST Response")
    print(f"Status: {error.code}")
    print("Body:")
    print(body)
except urllib.error.URLError as error:
    print("\nPOST request failed:", error.reason)