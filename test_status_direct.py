import requests
import json

# Test using curl-like approach
BASE_URL = "http://localhost:8000"

def test_with_direct_call():
    print("Testing status update with direct call...")
    
    # Login first
    login_data = {"username": "sunny", "password": "sunny123"}
    login_response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    
    if login_response.status_code != 200:
        print(f"Login failed: {login_response.status_code}")
        return
    
    token = login_response.json()["access_token"]
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Get a ticket ID
    tickets_response = requests.get(f"{BASE_URL}/tickets/admin/all", headers=headers)
    tickets = tickets_response.json()
    
    if not tickets:
        print("No tickets found")
        return
        
    ticket_id = tickets[0]["_id"]
    current_status = tickets[0]["status"]
    new_status = "closed" if current_status != "closed" else "open"
    
    print(f"Ticket ID: {ticket_id}")
    print(f"Current status: {current_status}")
    print(f"New status: {new_status}")
    
    # Try the PATCH request
    patch_url = f"{BASE_URL}/tickets/{ticket_id}/status"
    patch_data = json.dumps({"status": new_status})
    
    print(f"URL: {patch_url}")
    print(f"Data: {patch_data}")
    print(f"Headers: {headers}")
    
    response = requests.patch(patch_url, data=patch_data, headers=headers)
    
    print(f"Response status: {response.status_code}")
    print(f"Response text: {response.text}")
    
    if response.status_code == 200:
        print("✅ Success!")
    else:
        print("❌ Failed")

if __name__ == "__main__":
    test_with_direct_call()
