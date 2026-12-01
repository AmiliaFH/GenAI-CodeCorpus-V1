import urllib.request
import urllib.error
import json
import base64

USERNAME = 'admin'
PASSWORD = 'secret123'


def _basic_auth_header(username: str, password: str) -> str:
    token = f"{username}:{password}".encode("utf-8")
    b64 = base64.b64encode(token).decode("ascii")
    return f"Basic {b64}"


def do_get(url: str):
    req = urllib.request.Request(url, method="GET")
    req.add_header("Authorization", _basic_auth_header(USERNAME, PASSWORD))
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode("utf-8")
            try:
                parsed = json.loads(body)
            except Exception:
                parsed = body
            return resp.status, parsed
    except urllib.error.HTTPError as e:
        try:
            err_body = e.read().decode("utf-8")
        except Exception:
            err_body = str(e)
        return e.code, {"error": err_body}
    except urllib.error.URLError as e:
        return None, {"error": str(e)}


def do_post(url: str, payload: object):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", _basic_auth_header(USERNAME, PASSWORD))
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode("utf-8")
            try:
                parsed = json.loads(body)
            except Exception:
                parsed = body
            return resp.status, parsed
    except urllib.error.HTTPError as e:
        try:
            err_body = e.read().decode("utf-8")
        except Exception:
            err_body = str(e)
        return e.code, {"error": err_body}
    except urllib.error.URLError as e:
        return None, {"error": str(e)}


def main():
    get_url = "https://httpbin.org/basic-auth/admin/secret123"
    post_url = "https://httpbin.org/post"

    print("Performing authenticated GET:")
    status, body = do_get(get_url)
    print("GET status:", status)
    print("GET body:")
    try:
        print(json.dumps(body, indent=2))
    except Exception:
        print(body)

    print("\nPerforming authenticated POST:")
    payload = {"message": "hello", "value": 123}
    status, body = do_post(post_url, payload)
    print("POST status:", status)
    print("POST body:")
    try:
        print(json.dumps(body, indent=2))
    except Exception:
        print(body)


if __name__ == "__main__":
    main()
