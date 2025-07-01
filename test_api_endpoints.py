import requests
import json
import time
import getpass

# Wait for the server to start
time.sleep(3)

BASE_URL = "http://localhost:8000"

def pretty_print(data):
    print(json.dumps(data, indent=2))

# Step 1: Login to get token
def test_login():
    print("\n===== Testing Login =====")
    username = input("Enter your username: ")
    password = getpass.getpass("Enter your password: ")
    
    url = f"{BASE_URL}/auth/login"
    data = {
        "username": username,
        "password": password
    }
    
    response = requests.post(
        url,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    if response.status_code == 200:
        token = response.json().get("access_token")
        print(f"Login successful! Token: {token[:20]}...")
        return token
    else:
        print(f"Login failed with status code {response.status_code}")
        print(f"Response: {response.text}")
        return None

# Step 2: Test the /users/me endpoint
def test_me_endpoint(token):
    print("\n===== Testing /users/me Endpoint =====")
    url = f"{BASE_URL}/users/me"
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        user_data = response.json()
        print("User data retrieved successfully:")
        pretty_print(user_data)
        return user_data
    else:
        print(f"Failed to retrieve user data with status code {response.status_code}")
        print(f"Response: {response.text}")
        return None

# Step 3: Test the admin list users endpoint
def test_admin_list_users(token):
    print("\n===== Testing /users/admin/list Endpoint =====")
    url = f"{BASE_URL}/users/admin/list"
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        users_data = response.json()
        print(f"Retrieved {len(users_data)} users:")
        for user in users_data:
            print(f"- {user.get('username')} (Email: {user.get('email')}, Admin: {user.get('is_admin')}, Moderator: {user.get('is_moderator')})")
        return users_data
    else:
        print(f"Failed to retrieve users with status code {response.status_code}")
        print(f"Response: {response.text}")
        return None

# Main execution
if __name__ == "__main__":
    token = test_login()
    if token:
        user = test_me_endpoint(token)
        if user and user.get("is_admin"):
            test_admin_list_users(token)
        else:
            print("Current user is not an admin, skipping admin endpoint test")
