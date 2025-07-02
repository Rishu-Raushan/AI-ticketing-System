#!/usr/bin/env python3
"""
Test the /user/me endpoint specifically
"""
import requests

# Base URL
BASE_URL = "http://localhost:8001"

def test_user_me_endpoint():
    """Test the /user/me endpoint that the frontend auth uses"""
    print("=== TESTING /user/me ENDPOINT ===")
    
    # Login as rahul
    print("🔐 Logging in as rahul...")
    login_data = {
        "username": "rahul",
        "password": "rahul123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    if response.status_code != 200:
        print(f"❌ Login failed: {response.text}")
        return
    
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful")
    
    # Test /users/me endpoint
    print("\n📋 Testing /users/me endpoint...")
    response = requests.get(f"{BASE_URL}/users/me", headers=headers)
    
    if response.status_code == 200:
        user_data = response.json()
        print(f"✅ /users/me successful!")
        print(f"   Username: {user_data.get('username')}")
        print(f"   Is Moderator: {user_data.get('is_moderator')}")
        print(f"   Is Admin: {user_data.get('is_admin')}")
        print(f"   Email: {user_data.get('email')}")
        
        if user_data.get('is_moderator'):
            print("✅ User is correctly identified as moderator")
        else:
            print("❌ User is not identified as moderator - this could be the issue!")
            
    else:
        print(f"❌ /users/me failed: {response.status_code}")
        print(f"   Error: {response.text}")
        
        # Let's try to see what endpoints are available
        print("\n🔍 Checking available endpoints...")
        try:
            docs_response = requests.get(f"{BASE_URL}/docs")
            if docs_response.status_code == 200:
                print("   📚 API docs available at /docs")
        except:
            pass

if __name__ == "__main__":
    test_user_me_endpoint()
