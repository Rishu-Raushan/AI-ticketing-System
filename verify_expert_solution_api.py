#!/usr/bin/env python3
"""
Simple API test using direct HTTP requests
"""
import requests
import json

def test_comments_directly():
    base_url = "http://localhost:8000"
    
    print("=== Testing Comments API Directly ===\n")
    
    # Try to get comments without authentication first to see the structure
    try:
        # Just test the API structure - we know there should be a ticket with comments
        ticket_id = "6863edc83d9030c7a6e90bdd"  # Use a known ticket ID from the database
        
        print(f"Testing comments endpoint for ticket: {ticket_id}")
        
        # Try without auth to see what happens
        response = requests.get(f"{base_url}/tickets/{ticket_id}/comments")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 401:
            print("Authentication required (expected)")
        elif response.status_code == 200:
            comments = response.json()
            print(f"Found {len(comments)} comments")
            
            for comment in comments:
                print(f"Comment structure:")
                for key, value in comment.items():
                    print(f"  {key}: {value}")
                print()
        else:
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")

def create_simple_user_and_test():
    """Create a simple user for testing"""
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from app.core.database import db
    from app.core.security import get_password_hash
    from datetime import datetime
    import requests
    
    # Create a test user
    test_user = {
        "username": "testuser123",
        "email": "testuser123@example.com",
        "hashed_password": get_password_hash("testpass123"),
        "is_active": True,
        "is_admin": False,
        "is_moderator": False,
        "skills": [],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    # Check if user exists
    existing_user = db["users"].find_one({"username": "testuser123"})
    if not existing_user:
        result = db["users"].insert_one(test_user)
        print(f"✅ Created test user: {result.inserted_id}")
    else:
        print("Test user already exists")
    
    # Now try to login and test
    base_url = "http://localhost:8000"
    login_data = {
        "username": "testuser123",
        "password": "testpass123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/auth/login", data=login_data)
        if login_response.status_code == 200:
            print("✅ Login successful!")
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            
            # Get tickets first
            tickets_response = requests.get(f"{base_url}/tickets/", headers=headers)
            if tickets_response.status_code == 200:
                tickets = tickets_response.json()
                if tickets:
                    ticket_id = tickets[0]["_id"]
                    print(f"Testing with ticket: {tickets[0]['title']}")
                    
                    # Test enhanced comments
                    comments_response = requests.get(f"{base_url}/tickets/{ticket_id}/comments", headers=headers)
                    if comments_response.status_code == 200:
                        comments = comments_response.json()
                        
                        print(f"\n🎯 ENHANCED COMMENTS TEST RESULTS:")
                        print(f"Found {len(comments)} comments\n")
                        
                        for i, comment in enumerate(comments, 1):
                            print(f"Comment #{i}:")
                            print(f"  Content: {comment.get('comment', 'No content')[:80]}...")
                            
                            user_info = comment.get('user_info', {})
                            print(f"  User: {user_info.get('username', 'Unknown')}")
                            print(f"  Is Moderator: {user_info.get('is_moderator', False)}")
                            print(f"  Is Admin: {user_info.get('is_admin', False)}")
                            
                            if user_info.get('is_moderator') or user_info.get('is_admin'):
                                print("  🌟 *** EXPERT SOLUTION DETECTED! ***")
                            
                            print(f"  Timestamp: {comment.get('timestamp')}")
                            print()
                        
                        return True
                    else:
                        print(f"Error getting comments: {comments_response.status_code} - {comments_response.text}")
                else:
                    print("No tickets found")
            else:
                print(f"Error getting tickets: {tickets_response.status_code} - {tickets_response.text}")
        else:
            print(f"Login failed: {login_response.status_code} - {login_response.text}")
            
    except Exception as e:
        print(f"Error: {e}")
    
    return False

if __name__ == "__main__":
    # First try direct test
    test_comments_directly()
    print("\n" + "="*60 + "\n")
    
    # Then create user and test properly
    create_simple_user_and_test()
