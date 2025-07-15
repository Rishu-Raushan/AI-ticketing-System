#!/usr/bin/env python3
"""
Direct Email Test - Send Email Notification Immediately

This script directly tests the email notification system without relying on background processing.
"""

import asyncio
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.email_service_enhanced import EmailNotificationService

async def test_direct_email():
    """Test sending email notifications directly"""
    
    print("📧 Direct Email Notification Test")
    print("=" * 40)
    
    # Your actual email for testing
    test_email = "rishuraushan22@gmail.com"
    test_name = "Rishu Raushan"
    ticket_id = "TEST123"
    
    print(f"📧 Sending test emails to: {test_email}")
    print(f"👤 User name: {test_name}")
    print(f"🎫 Test ticket ID: {ticket_id}\n")
    
    # Test 1: Ticket Creation Email
    print("1️⃣ Testing Ticket Creation Email...")
    try:
        await EmailNotificationService.send_ticket_created_to_user(
            ticket_id=ticket_id,
            user_email=test_email,
            user_name=test_name,
            title="Test Email - Database Connection Issue",
            moderator_name="Alice Smith"
        )
        print("   ✅ Ticket creation email sent successfully!")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # Test 2: Moderator Response Email
    print("\n2️⃣ Testing Moderator Response Email...")
    try:
        await EmailNotificationService.send_moderator_response_to_user(
            ticket_id=ticket_id,
            user_email=test_email,
            user_name=test_name,
            moderator_name="Alice Smith",
            response_text="I've reviewed your database connection issue. Please try restarting your database service and clearing the connection pool. If the issue persists, please check your firewall settings and ensure port 5432 is open.",
            is_solution=True
        )
        print("   ✅ Moderator response email sent successfully!")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # Test 3: Status Update Email
    print("\n3️⃣ Testing Status Update Email...")
    try:
        await EmailNotificationService.send_status_update_notification(
            ticket_id=ticket_id,
            user_email=test_email,
            user_name=test_name,
            new_status="in_progress",
            moderator_name="Alice Smith"
        )
        print("   ✅ Status update email sent successfully!")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    print(f"\n🎉 Direct email test completed!")
    print(f"📧 Check your email inbox: {test_email}")
    print(f"📨 You should have received 3 test emails:")
    print(f"   ✉️  Ticket creation confirmation")
    print(f"   ✉️  Moderator expert solution response") 
    print(f"   ✉️  Status update notification")
    
    print(f"\n💡 Email Configuration:")
    print(f"   📤 SMTP Server: {os.getenv('SMTP_SERVER', 'Not configured')}")
    print(f"   📤 SMTP Port: {os.getenv('SMTP_PORT', 'Not configured')}")
    print(f"   📤 From Email: {os.getenv('FROM_EMAIL', 'Not configured')}")

if __name__ == "__main__":
    try:
        asyncio.run(test_direct_email())
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
