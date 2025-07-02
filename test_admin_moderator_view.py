#!/usr/bin/env python3
"""
Test the admin ticket viewing functionality for moderator assignments
"""
import requests

# Base URL
BASE_URL = "http://localhost:8000"

def test_admin_ticket_view():
    """Test admin endpoints for viewing moderator tickets"""
    print("=== TESTING ADMIN MODERATOR TICKET VIEW ===")
    
    # Login as admin (assuming sunny is admin based on debug script)
    print("🔐 Logging in as admin...")
    login_data = {
        "username": "sunny",
        "password": "sunny123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    if response.status_code != 200:
        print(f"❌ Admin login failed: {response.text}")
        return
    
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Admin login successful")
    
    # Test /tickets/admin/all endpoint
    print("\n📋 Testing /tickets/admin/all endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/tickets/admin/all", headers=headers)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            tickets = response.json()
            print(f"✅ Admin can see {len(tickets)} total tickets")
            
            # Group tickets by assigned moderator
            moderator_assignments = {}
            for ticket in tickets:
                if ticket.get('assigned_to_id'):
                    assigned_to = ticket.get('assigned_to_id')
                    if assigned_to not in moderator_assignments:
                        moderator_assignments[assigned_to] = []
                    moderator_assignments[assigned_to].append(ticket['title'])
            
            print("\n📊 Ticket assignments by moderator:")
            for moderator_id, ticket_titles in moderator_assignments.items():
                print(f"   {moderator_id}: {len(ticket_titles)} tickets")
                for title in ticket_titles[:3]:  # Show first 3
                    print(f"      - {title}")
                if len(ticket_titles) > 3:
                    print(f"      ... and {len(ticket_titles) - 3} more")
            
            # Test filtering for a specific moderator (using one we know has tickets)
            if moderator_assignments:
                test_moderator_id = list(moderator_assignments.keys())[0]
                filtered_tickets = [t for t in tickets if t.get('assigned_to_id') == test_moderator_id]
                print(f"\n🎯 Filtering test for moderator {test_moderator_id}:")
                print(f"   Found {len(filtered_tickets)} assigned tickets")
                
        else:
            print(f"❌ Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test regular tickets endpoint for comparison
    print("\n📋 Testing /tickets/ endpoint for comparison...")
    try:
        response = requests.get(f"{BASE_URL}/tickets/", headers=headers)
        if response.status_code == 200:
            user_tickets = response.json()
            print(f"✅ Regular endpoint returns {len(user_tickets)} tickets for admin")
        else:
            print(f"❌ Regular endpoint error: {response.text}")
    except Exception as e:
        print(f"❌ Regular endpoint exception: {e}")

if __name__ == "__main__":
    test_admin_ticket_view()
