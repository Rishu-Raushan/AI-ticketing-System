import requests

def test_stats_endpoint():
    """Test the ticket stats endpoint"""
    BASE_URL = "http://localhost:8000"
    
    print("🧪 TESTING STATS ENDPOINT")
    print("=" * 40)
    
    # Login as admin
    login_response = requests.post(f"{BASE_URL}/auth/login", 
                                 data={'username': 'sunny', 'password': 'sunny123'})
    
    if login_response.status_code != 200:
        print("❌ Login failed")
        return
    
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    print("✅ Login successful")
    
    # Test basic stats
    try:
        stats_response = requests.get(f"{BASE_URL}/tickets/stats", headers=headers)
        print(f"📊 Stats endpoint status: {stats_response.status_code}")
        
        if stats_response.status_code == 200:
            stats_data = stats_response.json()
            print(f"📈 Stats data: {stats_data}")
        else:
            print(f"❌ Stats error: {stats_response.text}")
    except Exception as e:
        print(f"❌ Stats request failed: {e}")
    
    # Test by-type stats
    try:
        type_response = requests.get(f"{BASE_URL}/tickets/stats/by-type", headers=headers)
        print(f"📊 By-type endpoint status: {type_response.status_code}")
        
        if type_response.status_code == 200:
            type_data = type_response.json()
            print(f"📈 Type data: {type_data}")
        else:
            print(f"❌ Type error: {type_response.text}")
    except Exception as e:
        print(f"❌ Type request failed: {e}")
    
    # Test by-priority stats
    try:
        priority_response = requests.get(f"{BASE_URL}/tickets/stats/by-priority", headers=headers)
        print(f"📊 By-priority endpoint status: {priority_response.status_code}")
        
        if priority_response.status_code == 200:
            priority_data = priority_response.json()
            print(f"📈 Priority data: {priority_data}")
        else:
            print(f"❌ Priority error: {priority_response.text}")
    except Exception as e:
        print(f"❌ Priority request failed: {e}")
    
    # Test actual ticket count in database
    try:
        admin_all_response = requests.get(f"{BASE_URL}/tickets/admin/all", headers=headers)
        if admin_all_response.status_code == 200:
            all_tickets = admin_all_response.json()
            print(f"📋 Total tickets in DB: {len(all_tickets)}")
            
            # Count by status
            open_count = len([t for t in all_tickets if t.get('status') == 'open'])
            closed_count = len([t for t in all_tickets if t.get('status') == 'closed'])
            in_progress_count = len([t for t in all_tickets if t.get('status') == 'in_progress'])
            
            print(f"   Open: {open_count}")
            print(f"   Closed: {closed_count}")
            print(f"   In Progress: {in_progress_count}")
            
        else:
            print(f"❌ Could not get all tickets: {admin_all_response.status_code}")
    except Exception as e:
        print(f"❌ All tickets request failed: {e}")

if __name__ == "__main__":
    test_stats_endpoint()
