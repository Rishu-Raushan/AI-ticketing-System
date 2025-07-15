#!/usr/bin/env python3
"""
Test script to verify the dashboard UI improvements are working correctly.
This script will create some test tickets and check that they display properly.
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
TEST_USER = {
    "username": "testuser_ui",
    "email": "testuser_ui@example.com", 
    "password": "testpass123"
}

def create_test_user():
    """Create a test user for UI testing"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=TEST_USER,
            headers={"Content-Type": "application/json"}
        )
        print(f"✅ User creation response: {response.status_code}")
        if response.status_code in [200, 201]:
            return True
        elif response.status_code == 400 and "already registered" in response.text:
            print("✅ User already exists, continuing...")
            return True
    except Exception as e:
        print(f"❌ Error creating user: {e}")
        return False
    return False

def login_user():
    """Login the test user and get token"""
    try:
        login_data = {
            "username": TEST_USER["username"],
            "password": TEST_USER["password"]
        }
        response = requests.post(
            f"{BASE_URL}/auth/token",
            data=login_data,  # Using form data for OAuth2
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            token_data = response.json()
            return token_data.get("access_token")
        else:
            print(f"❌ Login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None

def create_test_tickets(token):
    """Create various test tickets with different priorities and statuses"""
    headers = {"Authorization": f"Bearer {token}"}
    
    test_tickets = [
        {
            "title": "🚨 Critical System Outage - Database Connection Lost",
            "description": "Our main production database has lost connection and users cannot access the application. This is affecting all customers and needs immediate attention. Error logs show connection timeout issues.",
            "priority": "high"
        },
        {
            "title": "🔧 Implement User Profile Dashboard",
            "description": "Create a comprehensive user profile dashboard where users can manage their account settings, view activity history, and update personal information. Should include profile picture upload functionality.",
            "priority": "medium"
        },
        {
            "title": "🐛 Minor UI Bug in Navigation Menu",
            "description": "The navigation menu dropdown occasionally doesn't close properly on mobile devices. It's a minor issue but affects user experience on mobile phones.",
            "priority": "low"
        },
        {
            "title": "⚡ Performance Optimization for Search Feature",
            "description": "The search functionality is taking too long to return results when dealing with large datasets. We need to implement indexing and caching to improve response times.",
            "priority": "medium"
        },
        {
            "title": "🔐 Security Vulnerability in Authentication",
            "description": "Discovered a potential security vulnerability in our authentication system that could allow unauthorized access. This needs to be patched immediately to prevent any security breaches.",
            "priority": "high"
        }
    ]
    
    created_tickets = []
    
    for ticket_data in test_tickets:
        try:
            response = requests.post(
                f"{BASE_URL}/tickets/ai-create",
                json=ticket_data,
                headers=headers
            )
            
            if response.status_code in [200, 201]:
                ticket = response.json()
                created_tickets.append(ticket)
                print(f"✅ Created ticket: {ticket_data['title'][:50]}...")
                time.sleep(1)  # Small delay between requests
            else:
                print(f"❌ Failed to create ticket: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Error creating ticket: {e}")
    
    return created_tickets

def test_ticket_retrieval(token):
    """Test retrieving tickets to ensure they display correctly"""
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/tickets/", headers=headers)
        if response.status_code == 200:
            tickets = response.json()
            print(f"✅ Retrieved {len(tickets)} tickets successfully")
            
            # Display ticket information
            for ticket in tickets:
                print(f"📋 Ticket: {ticket.get('title', 'No title')}")
                print(f"   Priority: {ticket.get('priority', 'unknown')}")
                print(f"   Status: {ticket.get('status', 'unknown')}")
                print(f"   Skills: {ticket.get('required_skills', [])}")
                print("   ---")
                
            return True
        else:
            print(f"❌ Failed to retrieve tickets: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error retrieving tickets: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 Starting Dashboard UI Test")
    print("=" * 50)
    
    # Step 1: Create test user
    print("\n1️⃣ Creating test user...")
    if not create_test_user():
        print("❌ Failed to create test user")
        return
    
    # Step 2: Login
    print("\n2️⃣ Logging in...")
    token = login_user()
    if not token:
        print("❌ Failed to login")
        return
    print("✅ Login successful")
    
    # Step 3: Create test tickets
    print("\n3️⃣ Creating test tickets...")
    tickets = create_test_tickets(token)
    print(f"✅ Created {len(tickets)} test tickets")
    
    # Step 4: Test ticket retrieval
    print("\n4️⃣ Testing ticket retrieval...")
    if test_ticket_retrieval(token):
        print("✅ Ticket retrieval successful")
    
    print("\n" + "=" * 50)
    print("🎉 Dashboard UI Test Complete!")
    print(f"🌐 Visit http://localhost:3000 to see the updated UI")
    print(f"👤 Login with: {TEST_USER['username']} / {TEST_USER['password']}")
    print("=" * 50)

if __name__ == "__main__":
    main()
