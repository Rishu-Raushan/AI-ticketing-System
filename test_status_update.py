import requests
import json

# Test the new status update endpoint
BASE_URL = "http://localhost:8000"

def test_status_update():
    print("Testing status update endpoint...")
    
    # First, login as admin to get a token
    login_data = {
        "username": "sunny",
        "password": "sunny123"
    }
    
    try:
        login_response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
        if login_response.status_code != 200:
            print(f"Login failed: {login_response.status_code} - {login_response.text}")
            return
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get list of tickets first
        tickets_response = requests.get(f"{BASE_URL}/tickets/admin/all", headers=headers)
        if tickets_response.status_code != 200:
            print(f"Failed to get tickets: {tickets_response.status_code}")
            return
        
        tickets = tickets_response.json()
        if not tickets:
            print("No tickets found to test status update")
            return
        
        # Test updating status of first ticket
        ticket_id = tickets[0]["_id"]
        current_status = tickets[0]["status"]
        new_status = "in_progress" if current_status == "open" else "open"
        
        print(f"Updating ticket {ticket_id} from {current_status} to {new_status}")
        
        # Test status update
        status_data = {"status": new_status}
        update_response = requests.patch(
            f"{BASE_URL}/tickets/{ticket_id}/status", 
            json=status_data,
            headers=headers
        )
        
        if update_response.status_code == 200:
            print("✅ Status update successful!")
            print(f"Response: {update_response.json()}")
            
            # Verify the status was updated
            verify_response = requests.get(f"{BASE_URL}/tickets/{ticket_id}", headers=headers)
            if verify_response.status_code == 200:
                updated_ticket = verify_response.json()
                print(f"Verified status: {updated_ticket['status']}")
                if updated_ticket['status'] == new_status:
                    print("✅ Status successfully updated and verified!")
                else:
                    print("❌ Status update not reflected in ticket data")
            else:
                print("⚠️ Could not verify status update")
        else:
            print(f"❌ Status update failed: {update_response.status_code}")
            print(f"Error: {update_response.text}")
            
    except Exception as e:
        print(f"❌ Error during test: {e}")

if __name__ == "__main__":
    test_status_update()
