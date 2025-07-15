#!/usr/bin/env python3
"""
Test HTML email with the updated email utility
"""

import asyncio
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.email_utils import send_email

async def test_updated_html_email():
    """Test the updated HTML email functionality"""
    
    print("🧪 Testing Updated HTML Email Functionality")
    print("=" * 50)
    
    # Test email content
    to_email = "test@example.com"  # Will go to Mailtrap
    subject = "✅ HTML Email Test - Updated Format"
    
    # Create a comprehensive HTML email
    html_content = """
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background-color: #f9f9f9; padding: 20px;">
        <div style="background-color: #1976d2; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0;">
            <h1 style="margin: 0; font-size: 24px;">🎫 AI Ticket System</h1>
            <p style="margin: 5px 0 0 0; opacity: 0.9;">HTML Email Rendering Test</p>
        </div>
        <div style="background-color: white; padding: 30px; border-radius: 0 0 8px 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
            
            <h2 style="color: #4caf50; margin-bottom: 20px;">✅ HTML Email Test</h2>
            
            <p>This email is testing the <strong>updated HTML email functionality</strong>.</p>
            
            <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #333;">Test Details</h3>
                <p><strong>Format:</strong> HTML with proper DOCTYPE</p>
                <p><strong>Method:</strong> Simple MIMEText</p>
                <p><strong>Status:</strong> <span style="color: #2196f3; font-weight: bold;">Testing</span></p>
                <p><strong>Expected:</strong> Should render as HTML in Mailtrap</p>
            </div>
            
            <div style="background-color: #e8f5e8; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <p style="margin: 0; color: #2e7d32;">
                    📧 If you can see this email formatted properly with colors and styles, the HTML fix is working!
                </p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="http://localhost:3000" style="background-color: #1976d2; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                    🔗 Test Button Link
                </a>
            </div>
            
            <h3 style="color: #ff9800;">Features to Verify:</h3>
            <ul style="color: #333;">
                <li>✅ <strong>Bold text</strong> formatting</li>
                <li>🎨 <span style="color: #e91e63;">Colored text</span> rendering</li>
                <li>📦 Background colors and boxes</li>
                <li>🔗 Button links with styling</li>
                <li>📝 Lists and structure</li>
            </ul>
            
        </div>
        
        <div style="margin-top: 20px; padding: 20px; text-align: center; color: #666; font-size: 12px; background-color: #f0f0f0; border-radius: 8px;">
            <p style="margin: 0;">This is an automated test message from AI Ticket System.</p>
            <p style="margin: 5px 0 0 0;">Testing HTML email rendering capability.</p>
        </div>
    </div>
    """
    
    try:
        print(f"📧 Sending HTML test email to: {to_email}")
        print(f"📝 Subject: {subject}")
        print(f"🔧 Using updated email utility with proper HTML structure...")
        
        # Send the email
        success = await send_email(to_email, subject, html_content, is_html=True)
        
        if success:
            print("✅ HTML email sent successfully!")
            print("\n📋 Next Steps:")
            print("1. Check your Mailtrap inbox")
            print("2. Look for the email with subject: 'HTML Email Test - Updated Format'")
            print("3. Verify that the 'HTML' tab shows properly formatted content")
            print("4. The email should have colors, formatting, and styled elements")
            print("\n🎯 Expected Result:")
            print("- The email should display as formatted HTML, not raw HTML source")
            print("- You should see colors, buttons, and styled content")
            print("- The HTML tab in Mailtrap should show rendered content")
        else:
            print("❌ Failed to send HTML email")
            
    except Exception as e:
        print(f"❌ Error in HTML email test: {str(e)}")

# Also test a ticket creation email using the real service
async def test_real_ticket_email():
    """Test with the actual ticket email service"""
    print("\n" + "=" * 50)
    print("🎫 Testing Real Ticket Email Template")
    print("=" * 50)
    
    try:
        from app.services.email_service_enhanced import EmailNotificationService
        
        # Send a real ticket creation email
        await EmailNotificationService.send_ticket_created_to_user(
            ticket_id="TEST123",
            user_email="test@example.com",
            user_name="Test User",
            title="HTML Email Rendering Test Ticket",
            moderator_name="Test Moderator"
        )
        
        print("✅ Real ticket email sent!")
        print("📧 Check Mailtrap for: 'Ticket Created Successfully - #TEST123'")
        
    except Exception as e:
        print(f"❌ Error sending real ticket email: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_updated_html_email())
    asyncio.run(test_real_ticket_email())
