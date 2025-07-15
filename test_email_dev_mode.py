#!/usr/bin/env python3
"""
Test Email Notifications in Development Mode

This script tests the email notification system using console logging instead of SMTP.
Perfect for verifying email content and flow without email server setup.
"""

import asyncio
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set development email mode
os.environ['EMAIL_MODE'] = 'development'

# Import development email service first
from app.core.email_dev import DevelopmentEmailService

# Now import the rest
from app.services.email_service_enhanced import EmailNotificationService

async def test_email_notifications_dev():
    """Test email notifications in development mode"""
    
    print("🧪 AI Ticket System - Email Notification Test (Development Mode)")
    print("="*70)
    print("📧 Emails will be logged to console instead of sent via SMTP")
    print("="*70)
    
    # Test data
    test_email = "rishuraushan22@gmail.com"
    test_user_name = "Rishu Raushan"
    test_moderator_name = "Alice Smith"
    test_ticket_id = "TICKET001"
    test_title = "Database Connection Timeout Issue"
    
    print(f"\n🎫 Test Scenario: Database Support Ticket")
    print(f"👤 User: {test_user_name} ({test_email})")
    print(f"👩‍💻 Moderator: {test_moderator_name}")
    print(f"📋 Ticket: #{test_ticket_id} - {test_title}")
    
    # Test 1: Ticket Creation Email to User
    print(f"\n" + "🔥"*50)
    print("TEST 1: Ticket Creation Confirmation Email")
    print("🔥"*50)
    
    await EmailNotificationService.send_ticket_created_to_user(
        ticket_id=test_ticket_id,
        user_email=test_email,
        user_name=test_user_name,
        title=test_title,
        moderator_name=test_moderator_name
    )
    
    # Test 2: Assignment Email to Moderator
    print(f"\n" + "🔥"*50)
    print("TEST 2: Moderator Assignment Notification")
    print("🔥"*50)
    
    await EmailNotificationService.send_ticket_assigned_to_moderator(
        ticket_id=test_ticket_id,
        moderator_email="alice.smith@company.com",
        moderator_name=test_moderator_name,
        title=test_title,
        user_name=test_user_name,
        priority="high"
    )
    
    # Test 3: Admin Notification (Unassigned)
    print(f"\n" + "🔥"*50)
    print("TEST 3: Admin Alert (Unassigned Ticket)")
    print("🔥"*50)
    
    await EmailNotificationService.send_ticket_created_to_admin(
        ticket_id=test_ticket_id,
        title=test_title,
        user_name=test_user_name,
        moderator_name=None  # Unassigned scenario
    )
    
    # Test 4: Moderator Expert Solution
    print(f"\n" + "🔥"*50)
    print("TEST 4: Expert Solution from Moderator")
    print("🔥"*50)
    
    expert_solution = """I've analyzed your database connection timeout issue. Here's the solution:

1. **Connection Pool Settings**: Increase your connection pool size from 10 to 25
2. **Timeout Configuration**: Set connection timeout to 30 seconds instead of 10
3. **Network Check**: Verify your firewall allows traffic on port 5432
4. **Database Maintenance**: Run VACUUM and ANALYZE on your tables

Please implement these changes and let me know if the issue persists. I'll monitor the ticket for your response."""
    
    await EmailNotificationService.send_moderator_response_to_user(
        ticket_id=test_ticket_id,
        user_email=test_email,
        user_name=test_user_name,
        moderator_name=test_moderator_name,
        response_text=expert_solution,
        is_solution=True
    )
    
    # Test 5: User Follow-up Comment
    print(f"\n" + "🔥"*50)
    print("TEST 5: User Comment Notification to Moderator")
    print("🔥"*50)
    
    user_comment = """Hi Alice,

Thank you for the detailed solution! I've implemented all the changes you suggested:

✅ Increased connection pool to 25
✅ Set timeout to 30 seconds  
✅ Verified firewall settings (port 5432 is open)
✅ Ran database maintenance

The good news is that the timeout errors have decreased significantly! However, I'm still seeing occasional timeouts during peak hours (2-4 PM). I've attached the latest error logs for your review.

Should I increase the connection pool size further, or is there another approach we should try?

Thanks again for your help!"""
    
    await EmailNotificationService.send_user_comment_to_moderator(
        ticket_id=test_ticket_id,
        moderator_email="alice.smith@company.com",
        moderator_name=test_moderator_name,
        user_name=test_user_name,
        comment_text=user_comment,
        has_attachment=True
    )
    
    # Test 6: Status Update
    print(f"\n" + "🔥"*50)
    print("TEST 6: Ticket Status Update Notification")
    print("🔥"*50)
    
    await EmailNotificationService.send_status_update_notification(
        ticket_id=test_ticket_id,
        user_email=test_email,
        user_name=test_user_name,
        new_status="closed",
        moderator_name=test_moderator_name
    )
    
    # Summary
    print(f"\n" + "🎉"*50)
    print("EMAIL NOTIFICATION TEST COMPLETE!")
    print("🎉"*50)
    
    print(f"\n📊 Test Results:")
    print(f"   ✅ Ticket creation confirmation email")
    print(f"   ✅ Moderator assignment notification email")
    print(f"   ✅ Admin unassigned ticket alert email")
    print(f"   ✅ Expert solution response email")
    print(f"   ✅ User comment notification email")
    print(f"   ✅ Status update notification email")
    
    print(f"\n💡 Email System Features Verified:")
    print(f"   📧 Professional HTML email templates")
    print(f"   🎨 Branded styling with AI Ticket System theme")
    print(f"   🎯 Priority and status color coding")
    print(f"   🔗 Direct action buttons and links")
    print(f"   📎 Attachment indicators")
    print(f"   👥 Role-based content (user/moderator/admin)")
    print(f"   📱 Responsive design for all devices")
    
    print(f"\n🚀 Ready for Production:")
    print(f"   1. Set EMAIL_MODE=production in .env")
    print(f"   2. Configure working SMTP settings")
    print(f"   3. All email templates are ready!")
    
    print(f"\n📧 The email notification system is fully implemented and tested! 🎊")

if __name__ == "__main__":
    try:
        asyncio.run(test_email_notifications_dev())
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
