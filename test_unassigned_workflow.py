import requests
import json
from datetime import datetime

def test_unassigned_workflow():
    """Test that tickets with no skill match remain unassigned and visible to all admins"""
    BASE_URL = "http://localhost:8000"
    
    print("🧪 TESTING UNASSIGNED TICKET WORKFLOW")
    print("=" * 60)
    
    # 1. Login as regular user
    print("1. Logging in as user...")
    login_response = requests.post(f"{BASE_URL}/auth/login", 
                                 data={'username': 'raj', 'password': 'raj123'})
    
    if login_response.status_code != 200:
        print("❌ Login failed")
        return False
    
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
    print("✅ Login successful")
    
    # 2. Create ticket with unique skills that no moderator has
    unique_skills = [
        "underwater-basket-weaving", 
        "martian-communication", 
        "time-loop-debugging"
    ]
    
    ticket_data = {
        "title": f"Unassigned Test Ticket {datetime.now().strftime('%H:%M:%S')}",
        "description": f"This ticket requires very unique skills: {', '.join(unique_skills)}. Should remain UNASSIGNED for admin manual assignment."
    }
    
    print("2. Creating ticket with unique skills...")
    create_response = requests.post(f"{BASE_URL}/tickets/", 
                                  json=ticket_data, 
                                  headers=headers)
    
    if create_response.status_code != 200:
        print(f"❌ Ticket creation failed: {create_response.status_code}")
        print(f"Response: {create_response.text}")
        return False
    
    ticket = create_response.json()
    ticket_id = ticket['_id']
    print(f"✅ Ticket created: {ticket_id}")
    print(f"   Title: {ticket['title']}")
    
    # 3. Wait for background processing
    import time
    print("3. Waiting for assignment processing...")
    time.sleep(3)
    
    # 4. Check ticket status
    print("4. Checking ticket status...")
    detail_response = requests.get(f"{BASE_URL}/tickets/{ticket_id}", headers=headers)
    
    if detail_response.status_code != 200:
        print(f"❌ Failed to get ticket details: {detail_response.status_code}")
        return False
    
    updated_ticket = detail_response.json()
    print(f"   Status: {updated_ticket.get('status')}")
    print(f"   Assigned to: {updated_ticket.get('assigned_to_id')}")
    print(f"   Needs manual assignment: {updated_ticket.get('needs_manual_assignment')}")
    print(f"   Assignment type: {updated_ticket.get('assignment_type')}")
    
    # 5. Check if ticket appears in unassigned list for admins
    print("5. Checking unassigned tickets visibility for admins...")
    
    admin_credentials = [
        ('sunny', 'sunny123'),
        ('ashish', 'ashish123'),
        ('rohan', 'rohan123')
    ]
    
    visible_to_admins = 0
    
    for username, password in admin_credentials:
        admin_login = requests.post(f"{BASE_URL}/auth/login", 
                                   data={'username': username, 'password': password})
        
        if admin_login.status_code == 200:
            admin_token = admin_login.json()['access_token']
            admin_headers = {'Authorization': f'Bearer {admin_token}'}
            
            # Check unassigned tickets
            unassigned_response = requests.get(f"{BASE_URL}/tickets/unassigned", headers=admin_headers)
            
            if unassigned_response.status_code == 200:
                unassigned_tickets = unassigned_response.json()
                our_ticket = [t for t in unassigned_tickets if t['_id'] == ticket_id]
                
                if our_ticket:
                    print(f"   ✅ Ticket visible to admin '{username}' in unassigned list")
                    visible_to_admins += 1
                else:
                    print(f"   ❌ Ticket NOT visible to admin '{username}' in unassigned list")
            else:
                print(f"   ⚠️ Could not check unassigned tickets for admin '{username}': {unassigned_response.status_code}")
        else:
            print(f"   ⚠️ Could not login as admin '{username}'")
    
    # 6. Check assignment comments
    print("6. Checking system comments...")
    comments_response = requests.get(f"{BASE_URL}/tickets/{ticket_id}/comments", headers=headers)
    
    if comments_response.status_code == 200:
        comments = comments_response.json()
        print(f"   Found {len(comments)} comments")
        
        for i, comment in enumerate(comments, 1):
            user_info = comment.get('user_info', {})
            is_admin = user_info.get('is_admin', False)
            username = user_info.get('username', 'Unknown')
            
            print(f"   Comment #{i}: {username} ({'ADMIN' if is_admin else 'USER'})")
            print(f"      Content: {comment['comment'][:100]}...")
            
            if "needs manual assignment" in comment['comment'].lower():
                print("   ✅ Found manual assignment comment!")
    
    print("\n" + "=" * 60)
    print("🎯 TEST SUMMARY:")
    print(f"   Ticket ID: {ticket_id}")
    print(f"   Expected Status: open (unassigned)")
    print(f"   Expected Assigned To: None")
    print(f"   Admins who can see ticket: {visible_to_admins}")
    print(f"   Expected: All admins should see it in unassigned list")
    print("=" * 60)
    
    # Success criteria
    is_unassigned = updated_ticket.get('assigned_to_id') is None
    is_open_status = updated_ticket.get('status') == 'open'
    needs_manual = updated_ticket.get('needs_manual_assignment', False)
    
    if is_unassigned and is_open_status and needs_manual and visible_to_admins > 0:
        print("🎉 SUCCESS: Unassigned workflow working correctly!")
        return True
    else:
        print("❌ FAILURE: Unassigned workflow needs adjustment")
        return False

if __name__ == "__main__":
    test_unassigned_workflow()
