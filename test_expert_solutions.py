#!/usr/bin/env python3
"""
Test script to verify enhanced comments with user information
"""
import requests
import json

def test_enhanced_comments():
    base_url = "http://localhost:8000"
    
    # First login as a user to get a token
    login_data = {
        "username": "test_user",
        "password": "password123"
    }
    
    print("=== Testing Enhanced Comments API ===\n")
    
    try:
        # Login
        login_response = requests.post(f"{base_url}/auth/login", data=login_data)
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            
            # Get list of tickets to find one with comments
            tickets_response = requests.get(f"{base_url}/tickets/", headers=headers)
            if tickets_response.status_code == 200:
                tickets = tickets_response.json()
                
                for ticket in tickets[:3]:  # Check first 3 tickets
                    ticket_id = ticket["_id"]
                    print(f"Checking ticket: {ticket['title']}")
                    
                    # Get comments for this ticket
                    comments_response = requests.get(f"{base_url}/tickets/{ticket_id}/comments", headers=headers)
                    if comments_response.status_code == 200:
                        comments = comments_response.json()
                        
                        if comments:
                            print(f"Found {len(comments)} comments:")
                            for comment in comments:
                                print(f"  - Comment: {comment.get('comment', 'No content')[:50]}...")
                                user_info = comment.get('user_info', {})
                                print(f"    User: {user_info.get('username', 'Unknown')}")
                                print(f"    Is Moderator: {user_info.get('is_moderator', False)}")
                                print(f"    Is Admin: {user_info.get('is_admin', False)}")
                                
                                # Check if this is an expert solution
                                if user_info.get('is_moderator') or user_info.get('is_admin'):
                                    print("    *** EXPERT SOLUTION DETECTED ***")
                                print()
                        else:
                            print("  No comments found")
                    else:
                        print(f"  Error getting comments: {comments_response.status_code}")
                    
                    print("-" * 50)
            else:
                print(f"Error getting tickets: {tickets_response.status_code}")
                print(tickets_response.text)
        else:
            print(f"Login failed: {login_response.status_code}")
            print(login_response.text)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_enhanced_comments()
