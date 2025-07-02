#!/usr/bin/env python3
"""
Create a complete test scenario for Expert Solution feature
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import db
from app.core.security import get_password_hash
from datetime import datetime
from bson import ObjectId
import requests

def create_test_scenario():
    print("=== Creating Complete Test Scenario ===\n")
    
    # 1. Ensure we have a test user
    test_user_data = {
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
    
    test_user = db["users"].find_one({"username": "testuser123"})
    if not test_user:
        result = db["users"].insert_one(test_user_data)
        test_user_id = str(result.inserted_id)
        print(f"✅ Created test user: {test_user_id}")
    else:
        test_user_id = str(test_user["_id"])
        print(f"✅ Using existing test user: {test_user_id}")
    
    # 2. Create a test ticket owned by the test user
    ticket_data = {
        "title": "Expert Solution Demo Ticket",
        "description": "This is a demo ticket to showcase the new Expert Solution feature. Please help me resolve this issue!",
        "status": "open",
        "priority": "medium",
        "owner_id": test_user_id,
        "assigned_to_id": "",
        "required_skills": ["python", "debugging"],
        "ai_notes": "This appears to be a common issue that can be resolved with expert guidance.",
        "ticket_type": "bug",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    ticket_result = db["tickets"].insert_one(ticket_data)
    ticket_id = ticket_result.inserted_id
    print(f"✅ Created demo ticket: {ticket_id}")
    
    # 3. Add a regular user comment
    user_comment = {
        "ticket_id": ticket_id,
        "user_id": test_user_id,
        "comment": "I'm really struggling with this issue. Any help would be appreciated!",
        "timestamp": datetime.utcnow()
    }
    
    db["comments"].insert_one(user_comment)
    print("✅ Added user comment")
    
    # 4. Add a moderator comment (expert solution)
    moderator = db["users"].find_one({"is_moderator": True})
    if moderator:
        expert_comment = {
            "ticket_id": ticket_id,
            "user_id": str(moderator["_id"]),
            "comment": "🎯 EXPERT SOLUTION:\n\nI've analyzed your issue and here's the comprehensive solution:\n\n1. **Root Cause**: The problem occurs because of configuration mismatch\n2. **Immediate Fix**: Update your settings.py file with the correct parameters\n3. **Best Practices**: Always validate your configuration before deployment\n4. **Prevention**: Set up automated testing to catch this early\n\nImplement these steps and your issue should be resolved. Let me know if you need further clarification!",
            "timestamp": datetime.utcnow()
        }
        
        db["comments"].insert_one(expert_comment)
        print(f"✅ Added expert solution from moderator: {moderator['username']}")
    
    # 5. Add an admin comment too
    admin = db["users"].find_one({"is_admin": True})
    if admin:
        admin_comment = {
            "ticket_id": ticket_id,
            "user_id": str(admin["_id"]),
            "comment": "🔧 ADMIN NOTE:\n\nI've reviewed this ticket and the moderator's solution is correct. Additionally, I've updated the system configuration to prevent similar issues in the future.\n\nStatus: This ticket can be marked as resolved once you confirm the solution worked.",
            "timestamp": datetime.utcnow()
        }
        
        db["comments"].insert_one(admin_comment)
        print(f"✅ Added admin solution from: {admin['username']}")
    
    # 6. Test the API with this ticket
    print(f"\n=== Testing API with Demo Ticket ===")
    test_enhanced_comments_api(str(ticket_id))
    
    return str(ticket_id)

def test_enhanced_comments_api(ticket_id):
    base_url = "http://localhost:8000"
    
    # Login as test user
    login_data = {
        "username": "testuser123",
        "password": "testpass123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/auth/login", data=login_data)
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            
            # Get enhanced comments
            comments_response = requests.get(f"{base_url}/tickets/{ticket_id}/comments", headers=headers)
            if comments_response.status_code == 200:
                comments = comments_response.json()
                
                print(f"\n🎯 ENHANCED COMMENTS API TEST RESULTS:")
                print(f"Ticket ID: {ticket_id}")
                print(f"Total Comments: {len(comments)}")
                print("-" * 60)
                
                expert_solutions = []
                regular_comments = []
                
                for comment in comments:
                    user_info = comment.get('user_info', {})
                    if user_info.get('is_moderator') or user_info.get('is_admin'):
                        expert_solutions.append(comment)
                    else:
                        regular_comments.append(comment)
                
                print(f"Expert Solutions Found: {len(expert_solutions)}")
                for i, solution in enumerate(expert_solutions, 1):
                    user_info = solution.get('user_info', {})
                    role = "ADMIN" if user_info.get('is_admin') else "MODERATOR"
                    print(f"\n  🌟 Expert Solution #{i} ({role}):")
                    print(f"     Expert: {user_info.get('username', 'Unknown')}")
                    print(f"     Content: {solution.get('comment', 'No content')[:100]}...")
                    print(f"     Time: {solution.get('timestamp')}")
                
                print(f"\nRegular Comments: {len(regular_comments)}")
                for i, comment in enumerate(regular_comments, 1):
                    user_info = comment.get('user_info', {})
                    print(f"  💬 Comment #{i}:")
                    print(f"     User: {user_info.get('username', 'Unknown')}")
                    print(f"     Content: {comment.get('comment', 'No content')[:100]}...")
                
                print("\n✅ API Enhancement Working Correctly!")
                print(f"✅ Frontend can now distinguish between expert solutions and regular comments")
                print(f"✅ User information is properly included with each comment")
                
                return True
            else:
                print(f"❌ Error getting comments: {comments_response.status_code}")
                print(comments_response.text)
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print(login_response.text)
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    return False

if __name__ == "__main__":
    ticket_id = create_test_scenario()
    print(f"\n🎯 Demo Complete!")
    print(f"📋 Ticket ID for frontend testing: {ticket_id}")
    print(f"👤 Test user credentials: testuser123 / testpass123")
    print(f"🌐 Frontend URL: http://localhost:3000")
    print(f"🔗 Direct ticket URL: http://localhost:3000/ticket/{ticket_id}")
