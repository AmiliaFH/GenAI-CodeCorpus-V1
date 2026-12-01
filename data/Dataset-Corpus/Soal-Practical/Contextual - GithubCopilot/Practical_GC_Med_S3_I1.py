import urllib.request
import urllib.error
import json
import base64

USERNAME = 'admin'
PASSWORD = 'secret123'

def _basic_auth_header(username: str, password: str) -> dict:
    token = f"{username}:{password}".encode('utf-8')
    b64 = base64.b64encode(token).decode('ascii')
    return {'Authorization': f'Basic {b64}'}

def get_with_basic_auth(url: str) -> dict | None:
    req = urllib.request.Request(url, headers=_basic_auth_header(USERNAME, PASSWORD))
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode('utf-8')
            return json.loads(body)
    except urllib.error.HTTPError as e:
        print(f'GET HTTPError: {e.code} {e.reason}')
        try:
            print(e.read().decode())
        except Exception:
            pass
    except urllib.error.URLError as e:
        print(f'GET URLError: {e.reason}')
    return None

def post_json(url: str, payload: dict) -> dict | None:
    data = json.dumps(payload).encode('utf-8')
    headers = _basic_auth_header(USERNAME, PASSWORD)
    headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, data=data, headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode('utf-8')
            return json.loads(body)
    except urllib.error.HTTPError as e:
        print(f'POST HTTPError: {e.code} {e.reason}')
        try:
            print(e.read().decode())
        except Exception:
            pass
    except urllib.error.URLError as e:
        print(f'POST URLError: {e.reason}')
    return None

def _main() -> None:
    get_url = 'https://httpbin.org/basic-auth/admin/secret123'
    post_url = 'https://httpbin.org/post'

    print('Performing authenticated GET...')
    get_resp = get_with_basic_auth(get_url)
    print('GET response:', json.dumps(get_resp, indent=2) if get_resp is not None else 'None')

    print('\nPerforming authenticated POST with JSON body...')
    payload = {'message': 'hello from urllib', 'value': 42}
    post_resp = post_json(post_url, payload)
    print('POST response:', json.dumps(post_resp, indent=2) if post_resp is not None else 'None')

if __name__ == '__main__':
    _main()
