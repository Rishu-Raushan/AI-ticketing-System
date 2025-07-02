import requests
from bson import ObjectId

def check_moderator_assignments():
    """Check ticket assignments for moderators"""
    BASE_URL = "http://localhost:8000"
    
    print("=== CHECKING MODERATOR TICKET ASSIGNMENTS ===")
    
    # 1. Login as admin to see all data
    print("1. Logging in as admin...")
    admin_login = requests.post(f"{BASE_URL}/auth/login", data={'username': 'sunny', 'password': 'sunny123'})
    admin_token = admin_login.json()['access_token']
    admin_headers = {'Authorization': f'Bearer {admin_token}'}
    
    # 2. Get all users to see moderators
    print("2. Getting all users...")
    users_response = requests.get(f"{BASE_URL}/users/admin/list", headers=admin_headers)
    users = users_response.json()
    
    moderators = [u for u in users if u.get('is_moderator')]
    print(f"Found {len(moderators)} moderators:")
    for mod in moderators:
        print(f"   - {mod['username']} (ID: {mod['_id']})")
    
    # 3. Get all tickets to check assignments
    print("\n3. Checking ticket assignments...")
    tickets_response = requests.get(f"{BASE_URL}/tickets/admin/all", headers=admin_headers)
    tickets = tickets_response.json()
    
    print(f"Total tickets: {len(tickets)}")
    
    # Check assignment status
    assigned_tickets = [t for t in tickets if t.get('assigned_to_id')]
    unassigned_tickets = [t for t in tickets if not t.get('assigned_to_id')]
    
    print(f"Assigned tickets: {len(assigned_tickets)}")
    print(f"Unassigned tickets: {len(unassigned_tickets)}")
    
    # Show assignment details
    if assigned_tickets:
        print("\nAssigned tickets details:")
        for ticket in assigned_tickets[:5]:  # Show first 5
            assigned_to = ticket.get('assigned_to_id', 'None')
            # Find the user name
            assigned_user = next((u for u in users if u['_id'] == assigned_to), None)
            user_name = assigned_user['username'] if assigned_user else 'Unknown'
            print(f"   - '{ticket['title']}' assigned to: {user_name} ({assigned_to})")
    
    # 4. Test moderator-specific endpoints
    print("\n4. Testing moderator endpoints...")
    
    # Login as rahul (moderator)
    rahul_login = requests.post(f"{BASE_URL}/auth/login", data={'username': 'rahul', 'password': 'rahul123'})
    rahul_token = rahul_login.json()['access_token']
    rahul_headers = {'Authorization': f'Bearer {rahul_token}'}
    
    # Test assigned tickets endpoint
    assigned_response = requests.get(f"{BASE_URL}/tickets/assigned", headers=rahul_headers)
    print(f"   /tickets/assigned status: {assigned_response.status_code}")
    
    if assigned_response.status_code == 200:
        rahul_assigned = assigned_response.json()
        print(f"   Rahul's assigned tickets: {len(rahul_assigned)}")
        
        if rahul_assigned:
            print("   Rahul's tickets:")
            for ticket in rahul_assigned:
                print(f"      - {ticket['title']} (Status: {ticket.get('status', 'Unknown')})")
        else:
            print("   No tickets assigned to Rahul")
            
            # Check if any tickets should be assigned to rahul
            rahul_id = None
            for user in users:
                if user['username'] == 'rahul':
                    rahul_id = user['_id']
                    break
            
            if rahul_id:
                should_be_assigned = [t for t in tickets if t.get('assigned_to_id') == rahul_id]
                print(f"   Tickets that should be assigned to Rahul: {len(should_be_assigned)}")
    else:
        print(f"   Error: {assigned_response.text}")
    
    # 5. Check unassigned tickets
    unassigned_response = requests.get(f"{BASE_URL}/tickets/unassigned", headers=rahul_headers)
    print(f"   /tickets/unassigned status: {unassigned_response.status_code}")
    
    if unassigned_response.status_code == 200:
        unassigned_list = unassigned_response.json()
        print(f"   Unassigned tickets available: {len(unassigned_list)}")

if __name__ == "__main__":
    check_moderator_assignments()
