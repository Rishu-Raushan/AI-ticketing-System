#!/usr/bin/env python3
"""
Explain the difference between owned tickets vs assigned tickets for rahul
"""
import requests

# Base URL  
BASE_URL = "http://localhost:8000"

def explain_ticket_numbers():
    """Explain the difference between total tickets and assigned tickets"""
    print("=== EXPLAINING TICKET NUMBERS FOR RAHUL ===")
    
    # Login as admin to see all tickets
    print("🔐 Logging in as admin to see full picture...")
    login_data = {"username": "sunny", "password": "sunny123"}
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
        if response.status_code != 200:
            print(f"❌ Admin login failed: {response.text}")
            return
            
        admin_token = response.json()["access_token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        print("✅ Admin login successful")
        
        # Get all tickets from admin view
        response = requests.get(f"{BASE_URL}/tickets/admin/all", headers=admin_headers)
        if response.status_code != 200:
            print(f"❌ Failed to get admin tickets: {response.text}")
            return
            
        all_tickets = response.json()
        print(f"📊 Total tickets in system: {len(all_tickets)}")
        
        # Find rahul's user ID first
        users_response = requests.get(f"{BASE_URL}/users/admin/list", headers=admin_headers)
        if users_response.status_code == 200:
            users = users_response.json()
            rahul_user = next((u for u in users if u['username'] == 'rahul'), None)
            if rahul_user:
                rahul_id = rahul_user['_id']
                print(f"👤 Rahul's ID: {rahul_id}")
                
                # Analyze tickets
                tickets_owned_by_rahul = []
                tickets_assigned_to_rahul = []
                
                for ticket in all_tickets:
                    # Check if rahul created/owns this ticket
                    if ticket.get('created_by') == rahul_id:
                        tickets_owned_by_rahul.append(ticket)
                    
                    # Check if rahul is assigned to this ticket  
                    if ticket.get('assigned_to_id') == rahul_id:
                        tickets_assigned_to_rahul.append(ticket)
                
                print(f"\n📋 TICKETS OWNED BY RAHUL (Total Tickets): {len(tickets_owned_by_rahul)}")
                for i, ticket in enumerate(tickets_owned_by_rahul, 1):
                    print(f"   {i}. '{ticket.get('title')}' - Status: {ticket.get('status')}")
                    print(f"      Created by: rahul, Assigned to: {ticket.get('assigned_to_id', 'Unassigned')}")
                
                print(f"\n🎯 TICKETS ASSIGNED TO RAHUL (Assigned to Me): {len(tickets_assigned_to_rahul)}")
                for i, ticket in enumerate(tickets_assigned_to_rahul, 1):
                    print(f"   {i}. '{ticket.get('title')}' - Status: {ticket.get('status')}")
                    print(f"      Created by: {ticket.get('created_by', 'Unknown')}, Assigned to: rahul")
                
                print(f"\n📈 SUMMARY:")
                print(f"   📝 Tickets rahul CREATED (owns): {len(tickets_owned_by_rahul)}")
                print(f"   🔧 Tickets rahul must SOLVE (assigned): {len(tickets_assigned_to_rahul)}")
                print(f"\n💡 EXPLANATION:")
                print("   - 'Total Tickets' = Tickets that rahul reported/created")
                print("   - 'Assigned to Me' = Tickets that rahul needs to work on as a moderator")
                print("   - A moderator can create tickets (as a user) AND be assigned tickets (as a moderator)")
                
        else:
            print("❌ Could not get users list")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to backend - make sure it's running on port 8000")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    explain_ticket_numbers()
