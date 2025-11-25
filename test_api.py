import urllib.request
import urllib.parse

BASE_URL = "http://localhost:5000"

def test_api():
    # 1. Add User
    print("Adding user...")
    data = urllib.parse.urlencode({"name": "Test User", "color": "#FF0000"}).encode()
    req = urllib.request.Request(f"{BASE_URL}/users/add", data=data)
    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                print("User added successfully.")
    except Exception as e:
        print(f"Failed to add user: {e}")

    # 2. Get Users
    print("Fetching users...")
    try:
        with urllib.request.urlopen(f"{BASE_URL}/users") as response:
            content = response.read().decode('utf-8')
            if "Test User" in content:
                print("User found in list.")
            else:
                print("User NOT found in list.")
    except Exception as e:
        print(f"Failed to get users: {e}")

    # 3. Check Add Event Page
    print("Checking add event page...")
    try:
        with urllib.request.urlopen(f"{BASE_URL}/add") as response:
            if response.status == 200:
                print("Add event page accessible.")
    except Exception as e:
        print(f"Failed to access add event page: {e}")

    # 6. Add Midnight Crossing Event (Duration Bug Fix)
    print("Adding midnight crossing event...")
    data = urllib.parse.urlencode({
        "date": "2025-11-23",
        "title": "Late Night Event",
        "start_time": "23:00",
        "duration": "120" # Should be 2 hours, ending 01:00 next day
    }).encode()
    req = urllib.request.Request(f"{BASE_URL}/add", data=data)
    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                print("Midnight crossing event added successfully.")
    except Exception as e:
        print(f"Failed to add midnight crossing event: {e}")

if __name__ == "__main__":
    test_api()
