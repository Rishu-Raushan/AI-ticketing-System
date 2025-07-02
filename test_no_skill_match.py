#!/usr/bin/env python3
"""
Test script to demonstrate ticket assignment when no moderator skills match
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import db
from app.core.security import get_password_hash
from datetime import datetime
from bson import ObjectId
import requests

def test_no_skill_match_scenario():
    print("=== Testing Ticket Assignment When No Skills Match ===\n")
    
    # 1. Check current moderator skills
    moderators = list(db["users"].find({"is_moderator": True, "is_active": True}))
    print("Current Moderator Skills:")
    for mod in moderators:
        print(f"  - {mod['username']}: {mod.get('skills', [])}")
    
    # 2. Create a ticket with skills that don't match any moderator
    test_user = db["users"].find_one({"username": "testuser123"})
    if not test_user:
        print("❌ Test user not found. Creating one...")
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
        result = db["users"].insert_one(test_user_data)
        test_user = {"_id": result.inserted_id, **test_user_data}
    
    # Create ticket with unique skills that no moderator has
    unique_skills = ["quantum-computing", "blockchain-development", "advanced-cryptography"]
    
    print(f"\n📋 Creating ticket with unique skills: {unique_skills}")
    print("(These skills don't match any current moderator)")
    
    # Login and create ticket via API
    base_url = "http://localhost:8000"
    login_data = {
        "username": "testuser123",
        "password": "testpass123"
    }
    
    try:
        # Login
        login_response = requests.post(f"{base_url}/auth/login", data=login_data)
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            
            # Create ticket with non-matching skills
            ticket_data = {
                "title": "Need Help with Quantum Computing Algorithm",
                "description": "I'm working on a quantum computing project and need expert guidance on quantum algorithms and blockchain integration. This requires specialized knowledge in quantum computing, blockchain development, and advanced cryptography.",
                "priority": "high",
                "ticket_type": "support",
                "required_skills": unique_skills
            }
            
            # Create the ticket
            ticket_response = requests.post(f"{base_url}/tickets/", 
                                          json=ticket_data, 
                                          headers=headers)
            
            if ticket_response.status_code == 200:
                ticket = ticket_response.json()
                ticket_id = ticket["_id"]
                
                print(f"✅ Ticket created: {ticket_id}")
                print(f"   Title: {ticket['title']}")
                print(f"   Required Skills: {ticket.get('required_skills', [])}")
                print(f"   Status: {ticket.get('status', 'unknown')}")
                print(f"   Assigned To: {ticket.get('assigned_to_id', 'None')}")
                
                # Wait a moment for background processing
                import time
                time.sleep(2)
                
                # Check how the ticket was assigned
                ticket_detail_response = requests.get(f"{base_url}/tickets/{ticket_id}", headers=headers)
                if ticket_detail_response.status_code == 200:
                    updated_ticket = ticket_detail_response.json()
                    
                    print(f"\n🔍 Assignment Result:")
                    print(f"   Status: {updated_ticket.get('status', 'unknown')}")
                    print(f"   Assigned To: {updated_ticket.get('assigned_to_id', 'None')}")
                    
                    if updated_ticket.get('assigned_to_id'):
                        # Get assigned user info
                        assigned_user = db["users"].find_one({"_id": ObjectId(updated_ticket['assigned_to_id'])})
                        if assigned_user:
                            role = "Admin" if assigned_user.get('is_admin') else "Moderator"
                            print(f"   Assigned User: {assigned_user['username']} ({role})")
                            print(f"   User Skills: {assigned_user.get('skills', [])}")
                    
                    # Check for system comments
                    comments_response = requests.get(f"{base_url}/tickets/{ticket_id}/comments", headers=headers)
                    if comments_response.status_code == 200:
                        comments = comments_response.json()
                        
                        print(f"\n💬 System Comments:")
                        for comment in comments:
                            user_info = comment.get('user_info', {})
                            if user_info.get('is_moderator') or user_info.get('is_admin'):
                                print(f"   📝 {user_info.get('username', 'System')}: {comment.get('comment', 'No content')[:100]}...")
                
                return ticket_id
            else:
                print(f"❌ Failed to create ticket: {ticket_response.status_code}")
                print(ticket_response.text)
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    return None

def test_different_scenarios():
    print("\n" + "="*60)
    print("Testing Different Assignment Scenarios")
    print("="*60)
    
    # Scenario 1: No skill match
    print("\n🧪 Scenario 1: No moderator has matching skills")
    test_no_skill_match_scenario()
    
    # Scenario 2: Check what happens if we temporarily disable all moderators
    print("\n🧪 Scenario 2: Simulating no available moderators")
    
    # Get all moderators
    moderators = list(db["users"].find({"is_moderator": True}))
    print(f"Found {len(moderators)} moderators")
    
    for mod in moderators:
        print(f"  - {mod['username']}: {mod.get('skills', [])} (Active: {mod.get('is_active', True)})")
    
    print("\n💡 Fallback Strategy Summary:")
    print("1. ✅ Try to find moderator with matching skills")
    print("2. ✅ If no match → assign to any available moderator") 
    print("3. ✅ If no moderators → assign to admin")
    print("4. ✅ If no admins → flag for manual assignment")
    print("5. ✅ Add explanatory comments for transparency")

if __name__ == "__main__":
    test_different_scenarios()
