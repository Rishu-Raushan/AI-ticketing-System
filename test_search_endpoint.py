#!/usr/bin/env python3
"""
Test the /tickets/search endpoint to see what's causing the 400 error
"""
import requests

# Base URL
BASE_URL = "http://localhost:8000"

def test_tickets_endpoint():
    """Test the /tickets/ endpoint"""
    print("=== TESTING /tickets/ ENDPOINT ===")
    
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
    
    # Test /tickets/ endpoint with different parameters
    print("\n📋 Testing /tickets/ endpoint...")
    
    test_cases = [
        ("No parameters", {}),
        ("With limit", {"limit": 10}),
        ("With skip", {"skip": 0}),
        ("With skip and limit", {"skip": 0, "limit": 10}),
    ]
    
    for test_name, params in test_cases:
        print(f"\n🔍 Testing: {test_name}")
        print(f"   Parameters: {params}")
        
        try:
            response = requests.get(f"{BASE_URL}/tickets/", headers=headers, params=params)
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Success! Returned {len(data)} tickets")
                if data:
                    print(f"   📝 First ticket: {data[0].get('title', 'No title')}")
            else:
                print(f"   ❌ Error: {response.text}")
        except Exception as e:
            print(f"   ❌ Exception: {e}")

if __name__ == "__main__":
    test_tickets_endpoint()
