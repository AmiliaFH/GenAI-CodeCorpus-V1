import urllib.request
import urllib.error
import json
import base64

USERNAME = 'admin'
PASSWORD = 'secret123'


def create_basic_auth_header(username, password):
    """Create a Basic Auth header from username and password."""
    credentials = f"{username}:{password}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded}"


def make_get_request():
    """Make an authenticated GET request to httpbin.org/basic-auth/admin/secret123."""
    url = "https://httpbin.org/basic-auth/admin/secret123"
    
    try:
        request = urllib.request.Request(url)
        auth_header = create_basic_auth_header(USERNAME, PASSWORD)
        request.add_header("Authorization", auth_header)
        
        with urllib.request.urlopen(request) as response:
            data = response.read().decode()
            return json.loads(data)
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code}")
        return None
    except urllib.error.URLError as e:
        print(f"URL Error: {e.reason}")
        return None


def make_post_request(data):
    """Make an authenticated POST request to httpbin.org/post with JSON body."""
    url = "https://httpbin.org/post"
    
    try:
        json_data = json.dumps(data).encode('utf-8')
        request = urllib.request.Request(url, data=json_data, method='POST')
        request.add_header("Content-Type", "application/json")
        auth_header = create_basic_auth_header(USERNAME, PASSWORD)
        request.add_header("Authorization", auth_header)
        
        with urllib.request.urlopen(request) as response:
            response_data = response.read().decode()
            return json.loads(response_data)
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code}")
        return None
    except urllib.error.URLError as e:
        print(f"URL Error: {e.reason}")
        return None


if __name__ == "__main__":
    # Test GET request
    print("Making GET request...")
    get_result = make_get_request()
    if get_result:
        print("GET Response:", json.dumps(get_result, indent=2))
    
    # Test POST request
    print("\nMaking POST request...")
    post_data = {"message": "Hello", "timestamp": "2024-01-01"}
    post_result = make_post_request(post_data)
    if post_result:
        print("POST Response:", json.dumps(post_result, indent=2))
