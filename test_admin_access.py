import requests
import json
import sys
import webbrowser

def pretty_print(data):
    print(json.dumps(data, indent=2))

def test_admin_access():
    BASE_URL = "http://localhost:8000"
    
    # Hardcoded admin credentials - replace with your admin details
    username = "rishuraushan"  # Replace with your admin username
    password = "Rishabh@1234" # Replace with your admin password
    
    print("Testing admin access with user:", username)
    
    # Step 1: Login to get token
    login_url = f"{BASE_URL}/auth/login"
    login_data = {
        "username": username,
        "password": password
    }
    
    login_response = requests.post(
        login_url,
        data=login_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    if login_response.status_code != 200:
        print("Login failed:", login_response.text)
        return
    
    token = login_response.json()["access_token"]
    print(f"Login successful! Token: {token[:20]}...")
    
    # Step 2: Verify admin status
    me_url = f"{BASE_URL}/users/me"
    me_headers = {"Authorization": f"Bearer {token}"}
    
    me_response = requests.get(me_url, headers=me_headers)
    
    if me_response.status_code != 200:
        print("Failed to get user info:", me_response.text)
        return
    
    user_data = me_response.json()
    print("\nUser data:")
    pretty_print(user_data)
    
    # Check if user is admin
    if not user_data.get("is_admin"):
        print("\nThis user is not an admin. Please use admin credentials.")
        return
    
    print("\n✅ User is confirmed as admin!")
    
    # Step 3: Access admin list endpoint
    admin_list_url = f"{BASE_URL}/users/admin/list"
    admin_list_response = requests.get(admin_list_url, headers=me_headers)
    
    if admin_list_response.status_code != 200:
        print("Failed to access admin list:", admin_list_response.text)
        return
    
    print("\n✅ Admin API endpoint access confirmed!")
    
    # Step 4: Open frontend admin dashboard
    if len(sys.argv) > 1 and sys.argv[1] == "--browser":
        print("\nOpening admin dashboard in browser...")
        # First open login page
        webbrowser.open("http://localhost:3001")
        print("\nInstructions:")
        print(f"1. Login with username: {username} and your password")
        print("2. You should be automatically redirected to the admin dashboard")
        print("3. If not redirected, manually navigate to http://localhost:3001/admin")

if __name__ == "__main__":
    test_admin_access()
