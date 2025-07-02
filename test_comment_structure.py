#!/usr/bin/env python3
"""
Test script to examine comment structure and identify moderator comments
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import db
from bson import ObjectId
from pymongo import MongoClient
import json

def test_comment_structure():
    print("=== Testing Comment Structure ===\n")
    
    # Get a sample ticket with comments
    tickets_with_comments = list(db["tickets"].find({}).limit(5))
    
    for ticket in tickets_with_comments:
        ticket_id = ticket["_id"]
        print(f"Ticket ID: {ticket_id}")
        print(f"Title: {ticket.get('title', 'No title')}")
        print(f"Status: {ticket.get('status', 'No status')}")
        
        # Get comments for this ticket
        comments = list(db["comments"].find({"ticket_id": ticket_id}))
        
        if comments:
            print(f"Comments ({len(comments)}):")
            for comment in comments:
                user_id = comment.get("user_id")
                print(f"  - Comment ID: {comment['_id']}")
                print(f"    User ID: {user_id}")
                print(f"    Comment: {comment.get('comment', 'No content')[:100]}...")
                print(f"    Timestamp: {comment.get('timestamp')}")
                
                # Get user info to check if moderator
                if user_id:
                    try:
                        user = db["users"].find_one({"_id": ObjectId(user_id)})
                        if user:
                            print(f"    User: {user.get('username', 'Unknown')}")
                            print(f"    Is Moderator: {user.get('is_moderator', False)}")
                            print(f"    Is Admin: {user.get('is_admin', False)}")
                        else:
                            print(f"    User not found")
                    except Exception as e:
                        print(f"    Error getting user: {e}")
                print()
        else:
            print("  No comments found")
        
        print("-" * 50)
        print()

if __name__ == "__main__":
    test_comment_structure()
