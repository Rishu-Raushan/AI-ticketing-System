import requests

# Test ticket detail endpoint
def test_ticket_detail():
    # Login
    login_response = requests.post('http://localhost:8000/auth/login', 
                                 data={'username': 'sunny', 'password': 'sunny123'})
    
    if login_response.status_code != 200:
        print("Login failed")
        return
    
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    # Get tickets
    tickets_response = requests.get('http://localhost:8000/tickets/admin/all', headers=headers)
    
    if tickets_response.status_code != 200:
        print(f"Failed to get tickets: {tickets_response.status_code}")
        return
    
    tickets = tickets_response.json()
    print(f"Found {len(tickets)} tickets")
    
    if tickets:
        # Test first ticket
        ticket_id = tickets[0]['_id']
        print(f"Testing ticket ID: {ticket_id}")
        
        # Test GET ticket detail
        detail_response = requests.get(f'http://localhost:8000/tickets/{ticket_id}', headers=headers)
        print(f"Ticket detail response: {detail_response.status_code}")
        
        if detail_response.status_code != 200:
            print(f"Error: {detail_response.text}")
        else:
            print("✅ Ticket detail working!")
            print(f"Title: {detail_response.json().get('title', 'No title')}")

if __name__ == "__main__":
    test_ticket_detail()
