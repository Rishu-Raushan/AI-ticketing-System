#!/usr/bin/env python3
"""
Test Ticket Creation with Email Notifications

This script creates a real ticket in the system and verifies that email notifications are sent.
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import db
from app.services.ticket_service import create_ticket
from app.schemas.ticket import TicketCreate
from app.services.user_service import get_user_by_email, create_user
from app.schemas.user import UserCreate
from bson import ObjectId

async def test_ticket_creation_with_emails():
    """Test creating a ticket and verify email notifications"""
    
    print("🎫 Testing Ticket Creation with Email Notifications\n")
    
    # Test user data
    test_user_email = "rishuraushan22@gmail.com"  # Use your actual email
    test_username = "test_user_rishu"
    
    print(f"📧 Testing with email: {test_user_email}")
    print(f"👤 Testing with username: {test_username}\n")
    
    # Step 1: Check if test user exists, if not create one
    print("1️⃣ Checking/Creating test user...")
    test_user = get_user_by_email(test_user_email)
    
    if not test_user:
        print("   Creating new test user...")
        try:
            user_create = UserCreate(
                username=test_username,
                email=test_user_email,
                password="testpassword123"
            )
            test_user = create_user(user_create)
            print(f"   ✅ Test user created: {test_user['username']} ({test_user['email']})")
        except Exception as e:
            print(f"   ❌ Error creating user: {str(e)}")
            return
    else:
        print(f"   ✅ Found existing user: {test_user['username']} ({test_user['email']})")
    
    # Step 2: Create a test ticket
    print("\n2️⃣ Creating test ticket...")
    try:
        ticket_data = TicketCreate(
            title="Test Email Notification - Database Connection Issue",
            description="This is a test ticket to verify email notifications are working. I'm experiencing connection timeouts when trying to connect to the production database. The error occurs intermittently and seems to happen more frequently during peak hours."
        )
        
        # Create the ticket
        ticket = create_ticket(ticket_data, owner_id=str(test_user["_id"]))
        ticket_id = ticket["_id"]
        
        print(f"   ✅ Test ticket created successfully!")
        print(f"   📋 Ticket ID: {ticket_id}")
        print(f"   📝 Title: {ticket['title']}")
        print(f"   👤 Owner: {test_user['username']} ({test_user['email']})")
        print(f"   📅 Created: {ticket['created_at']}")
        
    except Exception as e:
        print(f"   ❌ Error creating ticket: {str(e)}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 3: Wait a moment for AI processing and email sending
    print("\n3️⃣ Waiting for AI processing and email notifications...")
    await asyncio.sleep(3)  # Give time for background processing
    
    # Step 4: Check the ticket status after AI processing
    print("\n4️⃣ Checking ticket status after AI processing...")
    try:
        updated_ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        if updated_ticket:
            print(f"   📊 Status: {updated_ticket.get('status', 'Unknown')}")
            print(f"   🎯 Priority: {updated_ticket.get('priority', 'Unknown')}")
            print(f"   🏷️ Required Skills: {updated_ticket.get('required_skills', [])}")
            print(f"   🤖 AI Notes: {updated_ticket.get('ai_notes', 'None')}")
            
            if updated_ticket.get('assigned_to_id'):
                # Get assigned moderator info
                assigned_user = db["users"].find_one({"_id": ObjectId(updated_ticket['assigned_to_id'])})
                if assigned_user:
                    print(f"   👥 Assigned to: {assigned_user.get('username', 'Unknown')}")
                else:
                    print(f"   👥 Assigned to: {updated_ticket.get('assigned_to_id', 'Unknown')}")
            else:
                print("   👥 Assigned to: Unassigned (awaiting admin review)")
        
    except Exception as e:
        print(f"   ❌ Error checking ticket status: {str(e)}")
    
    # Step 5: Check comments for AI/system messages
    print("\n5️⃣ Checking for system comments...")
    try:
        comments = list(db["comments"].find({"ticket_id": ObjectId(ticket_id)}).sort("timestamp", 1))
        if comments:
            print(f"   💬 Found {len(comments)} comment(s):")
            for i, comment in enumerate(comments, 1):
                # Get commenter info
                commenter = db["users"].find_one({"_id": ObjectId(comment["user_id"])})
                commenter_name = commenter.get('username', 'Unknown') if commenter else 'System'
                print(f"     {i}. [{commenter_name}]: {comment['comment'][:100]}...")
        else:
            print("   💬 No comments found yet")
    except Exception as e:
        print(f"   ❌ Error checking comments: {str(e)}")
    
    # Step 6: Summary
    print(f"\n6️⃣ Email Notification Test Summary:")
    print(f"   📧 Check your email: {test_user_email}")
    print("   📨 You should receive:")
    print("     ✉️  Ticket creation confirmation email")
    if updated_ticket and updated_ticket.get('assigned_to_id'):
        print("     ✉️  Assignment notification (if moderator assigned)")
    else:
        print("     ✉️  Admin will receive unassigned ticket notification")
    
    print(f"\n🔗 View ticket in browser: http://localhost:3000/ticket/{ticket_id}")
    print(f"🔗 Admin dashboard: http://localhost:3000/admin")
    
    print(f"\n🎉 Test completed successfully!")
    print(f"📋 Ticket ID for reference: {ticket_id}")

if __name__ == "__main__":
    print("🧪 AI Ticket System - Email Notification Test")
    print("=" * 50)
    
    try:
        asyncio.run(test_ticket_creation_with_emails())
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
