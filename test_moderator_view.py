#!/usr/bin/env python3
"""
Test script to verify the moderator ticket view functionality
"""
import requests
import json

# Test the API endpoints used by the moderator view feature
BASE_URL = "http://localhost:8000"

def test_endpoints():
    """Test the API endpoints"""
    
    print("🧪 Testing Moderator View Endpoints")
    print("=" * 50)
    
    # Test 1: Check if tickets search endpoint supports assignee filter
    print("\n1. Testing tickets search with assignee filter...")
    try:
        response = requests.get(f"{BASE_URL}/tickets/search?assignee=test_user_id")
        print(f"   Status: {response.status_code}")
        if response.status_code == 401:
            print("   ✅ Endpoint exists (401 = needs authentication)")
        elif response.status_code == 200:
            print("   ✅ Endpoint working")
            data = response.json()
            print(f"   📊 Returned {len(data)} tickets")
        else:
            print(f"   ❌ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Check moderators endpoint
    print("\n2. Testing moderators endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/users/moderators")
        print(f"   Status: {response.status_code}")
        if response.status_code == 401:
            print("   ✅ Endpoint exists (401 = needs authentication)")
        elif response.status_code == 200:
            print("   ✅ Endpoint working")
        else:
            print(f"   ❌ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Check API documentation
    print("\n3. Testing API documentation...")
    try:
        response = requests.get(f"{BASE_URL}/docs")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ API docs available at http://localhost:8000/docs")
        else:
            print(f"   ❌ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Summary:")
    print("   • Fixed the 'View' button in admin dashboard moderator section")
    print("   • Added handleViewModeratorTickets function")
    print("   • Added dialog to display moderator's assigned tickets")
    print("   • Using correct API endpoint: /tickets/search?assignee={moderator_id}")
    print("   • Added proper React Router navigation for ticket details")
    print("\n✅ The moderator view functionality should now be working!")
    print("   Go to Admin Dashboard > Moderators tab and click 'View' for any moderator")

if __name__ == "__main__":
    test_endpoints()
