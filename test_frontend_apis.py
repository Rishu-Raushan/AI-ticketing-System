#!/usr/bin/env python3
"""
Test script to verify API endpoints used by the frontend dashboard
"""
import requests
import json

# Base URL
BASE_URL = "http://localhost:8000"

def test_frontend_apis():
    """Test the API endpoints that the frontend Dashboard uses"""
    print("=== TESTING FRONTEND DASHBOARD API ENDPOINTS ===")
    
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
    
    # Test the endpoints that Dashboard.js calls
    print("\n📊 Testing Dashboard API calls...")
    
    # 1. /tickets/search (called by fetchTickets)
    print("1. Testing /tickets/search...")
    response = requests.get(f"{BASE_URL}/tickets/search", headers=headers)
    if response.status_code == 200:
        tickets = response.json()
        print(f"   ✅ Total tickets: {len(tickets)}")
    else:
        print(f"   ❌ Failed: {response.text}")
    
    # 2. /tickets/assigned (called by fetchTickets for moderators)
    print("2. Testing /tickets/assigned...")
    response = requests.get(f"{BASE_URL}/tickets/assigned", headers=headers)
    if response.status_code == 200:
        assigned_tickets = response.json()
        print(f"   ✅ Assigned tickets: {len(assigned_tickets)}")
        print(f"   📝 This should be the count shown in 'Assigned to Me' card")
        for i, ticket in enumerate(assigned_tickets[:3]):  # Show first 3
            print(f"      {i+1}. {ticket['title']} (Status: {ticket['status']})")
        if len(assigned_tickets) > 3:
            print(f"      ... and {len(assigned_tickets) - 3} more")
    else:
        print(f"   ❌ Failed: {response.text}")
    
    # 3. /tickets/unassigned (called by fetchTickets for moderators)
    print("3. Testing /tickets/unassigned...")
    response = requests.get(f"{BASE_URL}/tickets/unassigned", headers=headers)
    if response.status_code == 200:
        unassigned_tickets = response.json()
        print(f"   ✅ Unassigned tickets: {len(unassigned_tickets)}")
    else:
        print(f"   ❌ Failed: {response.text}")
    
    print("\n🎯 Expected Dashboard Display:")
    print(f"   Total Tickets: {len(tickets) if 'tickets' in locals() else 'Unknown'}")
    print(f"   Assigned to Me: {len(assigned_tickets) if 'assigned_tickets' in locals() else 'Unknown'}")
    print(f"   Unassigned: {len(unassigned_tickets) if 'unassigned_tickets' in locals() else 'Unknown'}")
    
    print("\n🔧 Frontend Fix Applied:")
    print("   - Changed useEffect dependency from [token] to [token, user]")
    print("   - Added user check in useEffect condition")
    print("   - This ensures assigned tickets are fetched after user data loads")

if __name__ == "__main__":
    test_frontend_apis()
