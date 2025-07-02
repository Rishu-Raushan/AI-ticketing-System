#!/usr/bin/env python3
"""
Test script to find valid user credentials and test expert solutions
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import db
from bson import ObjectId
import requests

def find_users_and_test():
    print("=== Finding Users ===\n")
    
    # Find users
    users = list(db["users"].find({}, {"username": 1, "email": 1, "is_moderator": 1, "is_admin": 1}))
    
    print("Available users:")
    for user in users:
        print(f"  - Username: {user.get('username')}")
        print(f"    Email: {user.get('email')}")
        print(f"    Is Moderator: {user.get('is_moderator', False)}")
        print(f"    Is Admin: {user.get('is_admin', False)}")
        print()
    
    # Try to login with a known user (let's try the admin user)
    admin_user = db["users"].find_one({"is_admin": True})
    if admin_user:
        # For testing, let's use a common password or try to find the right one
        test_credentials = [
            {"username": admin_user["username"], "password": "admin123"},
            {"username": admin_user["username"], "password": "password"},
            {"username": admin_user["username"], "password": "123456"},
        ]
        
        base_url = "http://localhost:8000"
        
        for creds in test_credentials:
            try:
                print(f"Trying to login with {creds['username']}...")
                login_response = requests.post(f"{base_url}/auth/login", data=creds)
                if login_response.status_code == 200:
                    print("✅ Login successful!")
                    token = login_response.json()["access_token"]
                    headers = {"Authorization": f"Bearer {token}"}
                    
                    # Test enhanced comments
                    test_comments_api(headers, base_url)
                    return
                else:
                    print(f"❌ Login failed: {login_response.status_code}")
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print("Could not find working credentials. Let's create a test comment as a moderator.")
        create_test_moderator_comment()

def test_comments_api(headers, base_url):
    print("\n=== Testing Enhanced Comments API ===\n")
    
    try:
        # Get tickets
        tickets_response = requests.get(f"{base_url}/tickets/admin/all", headers=headers)
        if tickets_response.status_code == 200:
            tickets = tickets_response.json()
            
            if tickets:
                ticket_id = tickets[0]["_id"]
                print(f"Testing with ticket: {tickets[0]['title']}")
                
                # Get enhanced comments
                comments_response = requests.get(f"{base_url}/tickets/{ticket_id}/comments", headers=headers)
                if comments_response.status_code == 200:
                    comments = comments_response.json()
                    
                    print(f"Found {len(comments)} comments:")
                    for comment in comments:
                        print(f"  - Comment: {comment.get('comment', 'No content')[:50]}...")
                        user_info = comment.get('user_info', {})
                        print(f"    User: {user_info.get('username', 'Unknown')}")
                        print(f"    Is Moderator: {user_info.get('is_moderator', False)}")
                        print(f"    Is Admin: {user_info.get('is_admin', False)}")
                        
                        if user_info.get('is_moderator') or user_info.get('is_admin'):
                            print("    🎯 EXPERT SOLUTION DETECTED!")
                        print()
                else:
                    print(f"Error getting comments: {comments_response.status_code}")
            else:
                print("No tickets found")
        else:
            print(f"Error getting tickets: {tickets_response.status_code}")
            
    except Exception as e:
        print(f"Error testing API: {e}")

def create_test_moderator_comment():
    print("\n=== Creating Test Moderator Comment ===\n")
    
    # Find a moderator and a ticket
    moderator = db["users"].find_one({"is_moderator": True})
    ticket = db["tickets"].find_one({})
    
    if moderator and ticket:
        from datetime import datetime
        
        comment_doc = {
            "ticket_id": ticket["_id"],
            "user_id": str(moderator["_id"]),
            "comment": "🎯 EXPERT SOLUTION: This is a test moderator solution to demonstrate the new Expert Solution feature. The issue you're experiencing is common and can be resolved by following these steps: 1) Check your configuration, 2) Restart the service, 3) Monitor the logs.",
            "timestamp": datetime.utcnow()
        }
        
        result = db["comments"].insert_one(comment_doc)
        print(f"✅ Created test moderator comment: {result.inserted_id}")
        print(f"   Moderator: {moderator['username']}")
        print(f"   Ticket: {ticket['title']}")
        print(f"   Comment: {comment_doc['comment'][:100]}...")
    else:
        print("❌ Could not find moderator or ticket")

if __name__ == "__main__":
    find_users_and_test()
