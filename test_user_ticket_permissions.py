#!/usr/bin/env python
"""
Test User Ticket Permissions

This script tests that users can only see their own tickets.
"""

import requests
import json
import getpass

BASE_URL = "http://localhost:8000"

def pretty_print(data):
    print(json.dumps(data, indent=2))

def test_ticket_permissions():
    print("\n===== Testing User Ticket Permissions =====")
    
    # Step 1: Login with user credentials
    print("\nStep 1: Login as regular user")
    username = input("Enter username: ")
    password = getpass.getpass("Enter password: ")
    
    data = {
        "username": username,
        "password": password
    }
    
    login_response = requests.post(
        f"{BASE_URL}/auth/login",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    if login_response.status_code != 200:
        print("Login failed:", login_response.text)
        return
    
    token = login_response.json()["access_token"]
    print(f"Login successful! Token: {token[:20]}...")
    
    # Step 2: Get user information
    print("\nStep 2: Getting user information")
    headers = {"Authorization": f"Bearer {token}"}
    user_response = requests.get(f"{BASE_URL}/users/me", headers=headers)
    
    if user_response.status_code != 200:
        print("Failed to get user info:", user_response.text)
        return
    
    user_data = user_response.json()
    print("User data:")
    print(f"Username: {user_data.get('username')}")
    print(f"Email: {user_data.get('email')}")
    print(f"Is Admin: {user_data.get('is_admin')}")
    print(f"Is Moderator: {user_data.get('is_moderator')}")
    
    # Step 3: List tickets (should only show user's own tickets)
    print("\nStep 3: Listing tickets")
    tickets_response = requests.get(f"{BASE_URL}/tickets", headers=headers)
    
    if tickets_response.status_code != 200:
        print("Failed to get tickets:", tickets_response.text)
        return
    
    tickets = tickets_response.json()
    print(f"Found {len(tickets)} tickets:")
    
    if tickets:
        for i, ticket in enumerate(tickets[:5]):  # Show first 5 tickets
            print(f"\nTicket {i+1}:")
            print(f"Title: {ticket.get('title')}")
            print(f"Status: {ticket.get('status')}")
            print(f"Owner ID: {ticket.get('owner_id')}")
    else:
        print("No tickets found for this user.")
        
    # Step 4: Search for tickets (should also be limited to user's tickets)
    print("\nStep 4: Searching tickets")
    search_response = requests.get(
        f"{BASE_URL}/tickets/search",
        headers=headers
    )
    
    if search_response.status_code != 200:
        print("Failed to search tickets:", search_response.text)
        return
    
    search_results = search_response.json()
    print(f"Found {len(search_results)} tickets in search results")
    
    # Check if all tickets belong to the current user
    user_id = user_data.get('_id')
    all_owned = all(ticket.get('owner_id') == user_id for ticket in search_results)
    
    if all_owned:
        print("\n✅ SUCCESS: All tickets belong to the current user!")
    else:
        print("\n❌ ERROR: Found tickets that don't belong to the current user!")

if __name__ == "__main__":
    test_ticket_permissions()
