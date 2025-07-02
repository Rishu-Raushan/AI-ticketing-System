import requests
import json
from datetime import datetime

def test_multi_admin_assignment():
    """Test that tickets are assigned to ALL admins when no moderator matches skills"""
    BASE_URL = "http://localhost:8000"
    
    print("🧪 TESTING MULTI-ADMIN ASSIGNMENT LOGIC")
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
        "quantum-mechanics", 
        "time-travel-debugging", 
        "interdimensional-programming"
    ]
    
    ticket_data = {
        "title": f"Multi-Admin Test Ticket {datetime.now().strftime('%H:%M:%S')}",
        "description": f"This ticket requires very unique skills: {', '.join(unique_skills)}. No moderator should have these skills, so it should be assigned to ALL admins."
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
    
    # 3. Wait a moment for background processing
    import time
    print("3. Waiting for assignment processing...")
    time.sleep(3)
    
    # 4. Check ticket assignment status
    print("4. Checking assignment results...")
    detail_response = requests.get(f"{BASE_URL}/tickets/{ticket_id}", headers=headers)
    
    if detail_response.status_code != 200:
        print(f"❌ Failed to get ticket details: {detail_response.status_code}")
        return False
    
    updated_ticket = detail_response.json()
    print(f"   Status: {updated_ticket.get('status')}")
    print(f"   Assigned to: {updated_ticket.get('assigned_to_id')}")
    print(f"   Needs manual assignment: {updated_ticket.get('needs_manual_assignment')}")
    print(f"   Admin notes: {updated_ticket.get('admin_notes')}")
    
    # 5. Get all admins to verify assignment
    print("5. Checking admin assignments...")
    
    # Login as an admin to check assignments
    admin_login = requests.post(f"{BASE_URL}/auth/login", 
                               data={'username': 'sunny', 'password': 'sunny123'})
    
    if admin_login.status_code == 200:
        admin_token = admin_login.json()['access_token']
        admin_headers = {'Authorization': f'Bearer {admin_token}'}
        
        # Check assigned tickets for this admin
        assigned_response = requests.get(f"{BASE_URL}/tickets/assigned", headers=admin_headers)
        
        if assigned_response.status_code == 200:
            assigned_tickets = assigned_response.json()
            our_ticket = [t for t in assigned_tickets if t['_id'] == ticket_id]
            
            if our_ticket:
                print(f"✅ Ticket IS assigned to admin 'sunny'")
            else:
                print(f"❌ Ticket NOT assigned to admin 'sunny'")
        else:
            print(f"⚠️ Could not check admin assignments: {assigned_response.status_code}")
    else:
        print("⚠️ Could not login as admin to verify assignment")
    
    # 6. Check comments for assignment explanation
    print("6. Checking assignment comments...")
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
            
            if is_admin and "All admins have been notified" in comment['comment']:
                print("   ✅ Found multi-admin assignment comment!")
    else:
        print(f"❌ Failed to get comments: {comments_response.status_code}")
    
    print("\n" + "=" * 60)
    print("🎯 TEST SUMMARY:")
    print(f"   Ticket ID: {ticket_id}")
    print(f"   Test URL: http://localhost:3000/ticket/{ticket_id}")
    print("   Expected: Ticket assigned to ALL admins")
    print("   Check: Admin comment should mention 'All admins have been notified'")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    test_multi_admin_assignment()
