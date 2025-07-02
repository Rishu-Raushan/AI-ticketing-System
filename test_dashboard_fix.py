#!/usr/bin/env python3
"""
Test script to verify the dashboard fix for moderator assigned tickets
"""
import requests
import json

# Base URL
BASE_URL = "http://localhost:8000"

def login_as_moderator():
    """Login as moderator - try rahul first"""
    print("🔐 Logging in as moderator rahul...")
    login_data = {
        "username": "rahul",
        "password": "rahul123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    if response.status_code == 200:
        token = response.json()["access_token"]
        print("✅ Login successful as rahul")
        return token, "rahul"
    else:
        print(f"❌ Login failed for rahul: {response.text}")
        return None, None

def test_moderator_endpoints(token):
    """Test moderator endpoints"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n📊 Testing moderator endpoints...")
    
    # Test /user/me
    print("1. Testing /user/me...")
    response = requests.get(f"{BASE_URL}/user/me", headers=headers)
    if response.status_code == 200:
        user_data = response.json()
        print(f"   ✅ User: {user_data['username']}")
        print(f"   ✅ Is Moderator: {user_data.get('is_moderator', False)}")
        print(f"   ✅ Is Admin: {user_data.get('is_admin', False)}")
    else:
        print(f"   ❌ Failed: {response.text}")
    
    # Test /tickets/assigned
    print("\n2. Testing /tickets/assigned...")
    response = requests.get(f"{BASE_URL}/tickets/assigned", headers=headers)
    if response.status_code == 200:
        assigned_tickets = response.json()
        print(f"   ✅ Assigned tickets count: {len(assigned_tickets)}")
        for ticket in assigned_tickets:
            print(f"   📝 {ticket['title']} (Status: {ticket['status']})")
    else:
        print(f"   ❌ Failed: {response.text}")
    
    # Test /tickets/unassigned
    print("\n3. Testing /tickets/unassigned...")
    response = requests.get(f"{BASE_URL}/tickets/unassigned", headers=headers)
    if response.status_code == 200:
        unassigned_tickets = response.json()
        print(f"   ✅ Unassigned tickets count: {len(unassigned_tickets)}")
    else:
        print(f"   ❌ Failed: {response.text}")
    
    # Test /tickets/search
    print("\n4. Testing /tickets/search...")
    response = requests.get(f"{BASE_URL}/tickets/search", headers=headers)
    if response.status_code == 200:
        all_tickets = response.json()
        print(f"   ✅ Total tickets count: {len(all_tickets)}")
    else:
        print(f"   ❌ Failed: {response.text}")

def main():
    print("=== TESTING DASHBOARD FIX FOR MODERATOR ASSIGNED TICKETS ===")
    
    # Login as moderator
    token, username = login_as_moderator()
    if not token:
        return
    
    # Test endpoints
    test_moderator_endpoints(token)
    
    print(f"\n🎯 Summary for user {username}:")
    print("- Backend should return assigned tickets for moderator")
    print("- Frontend should now fetch assigned tickets after user loads")
    print("- Check browser console for debug logs")
    print("- Dashboard should show correct 'Assigned to Me' count")

if __name__ == "__main__":
    main()
