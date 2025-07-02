#!/usr/bin/env python3
"""
Test script to examine database collections and structure
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import db
from bson import ObjectId
import json

def test_collections():
    print("=== Database Collections Overview ===\n")
    
    # List all collections
    collections = db.list_collection_names()
    print(f"Collections: {collections}\n")
    
    # Check tickets
    ticket_count = db["tickets"].count_documents({})
    print(f"Total tickets: {ticket_count}")
    
    if ticket_count > 0:
        sample_ticket = db["tickets"].find_one({})
        print("Sample ticket structure:")
        for key in sample_ticket.keys():
            print(f"  - {key}: {type(sample_ticket[key])}")
        print()
    
    # Check comments
    comment_count = db["comments"].count_documents({})
    print(f"Total comments: {comment_count}")
    
    if comment_count > 0:
        sample_comment = db["comments"].find_one({})
        print("Sample comment structure:")
        for key in sample_comment.keys():
            print(f"  - {key}: {type(sample_comment[key])}")
        print()
    
    # Check users
    user_count = db["users"].count_documents({})
    print(f"Total users: {user_count}")
    
    if user_count > 0:
        # Find a moderator
        moderator = db["users"].find_one({"is_moderator": True})
        if moderator:
            print("Sample moderator structure:")
            for key in moderator.keys():
                if key != "password":  # Don't print password
                    print(f"  - {key}: {moderator[key]}")
        else:
            print("No moderators found")
        print()
    
    # Check for any comments by moderators
    if comment_count > 0 and user_count > 0:
        moderators = list(db["users"].find({"is_moderator": True}, {"_id": 1}))
        moderator_ids = [str(m["_id"]) for m in moderators]
        
        if moderator_ids:
            moderator_comments = list(db["comments"].find({"user_id": {"$in": moderator_ids}}))
            print(f"Comments by moderators: {len(moderator_comments)}")
            
            if moderator_comments:
                for comment in moderator_comments[:3]:  # Show first 3
                    print(f"  - Moderator comment: {comment.get('comment', 'No content')[:50]}...")
            print()

if __name__ == "__main__":
    test_collections()
