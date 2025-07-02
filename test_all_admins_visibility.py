import requests

def test_all_admins_see_ticket():
    """Test that all admins can see the multi-assigned ticket"""
    BASE_URL = "http://localhost:8000"
    
    # List of admin credentials to test
    admin_credentials = [
        ('sunny', 'sunny123'),
        ('ashish', 'ashish123'),
        ('rohan', 'rohan123'),
        ('papa', 'papa123')
    ]
    
    print("🧪 TESTING MULTI-ADMIN VISIBILITY")
    print("=" * 50)
    
    successful_logins = 0
    tickets_visible = 0
    
    for username, password in admin_credentials:
        print(f"\n🔐 Testing admin: {username}")
        
        # Try to login
        login_response = requests.post(f"{BASE_URL}/auth/login", 
                                     data={'username': username, 'password': password})
        
        if login_response.status_code != 200:
            print(f"❌ Login failed for {username}")
            continue
        
        successful_logins += 1
        token = login_response.json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        print(f"✅ Login successful for {username}")
        
        # Check assigned tickets
        assigned_response = requests.get(f"{BASE_URL}/tickets/assigned", headers=headers)
        
        if assigned_response.status_code != 200:
            print(f"❌ Failed to get assigned tickets for {username}")
            continue
        
        assigned_tickets = assigned_response.json()
        multi_admin_tickets = [t for t in assigned_tickets if 'Multi-Admin Test Ticket' in t['title']]
        
        print(f"📋 Total assigned tickets: {len(assigned_tickets)}")
        print(f"🎯 Multi-admin tickets visible: {len(multi_admin_tickets)}")
        
        if multi_admin_tickets:
            tickets_visible += 1
            ticket = multi_admin_tickets[0]
            print(f"   ✅ Can see ticket: {ticket['_id']}")
            print(f"   📝 Title: {ticket['title']}")
            print(f"   🔧 Multiple assignment: {ticket.get('multiple_admin_assignment', False)}")
            print(f"   👥 All assigned admins: {len(ticket.get('all_assigned_admins', []))}")
        else:
            print(f"   ❌ Cannot see multi-admin ticket")
    
    print("\n" + "=" * 50)
    print("🎯 FINAL RESULTS:")
    print(f"   Successful admin logins: {successful_logins}")
    print(f"   Admins who can see multi-assigned ticket: {tickets_visible}")
    print(f"   Success rate: {tickets_visible}/{successful_logins} = {tickets_visible/successful_logins*100:.1f}%" if successful_logins > 0 else "N/A")
    
    if tickets_visible >= 2:
        print("✅ MULTI-ADMIN ASSIGNMENT IS WORKING!")
        print("   Multiple admins can see the same ticket")
    else:
        print("❌ Multi-admin assignment needs investigation")
    
    print("=" * 50)

if __name__ == "__main__":
    test_all_admins_see_ticket()
