#!/usr/bin/env python3
"""
Test HTML Email Formatting

This script tests sending properly formatted HTML emails to verify they render correctly.
"""

import asyncio
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.email_utils import send_email

async def test_html_email():
    """Test sending a properly formatted HTML email"""
    
    print("📧 Testing HTML Email Formatting")
    print("=" * 40)
    
    # Your email
    test_email = "rishuraushan22@gmail.com"
    
    # Create a test HTML email
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI Ticket System - Test Email</title>
    </head>
    <body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f5f5f5;">
        
        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff;">
            
            <!-- Header -->
            <div style="background-color: #1976d2; color: white; padding: 30px 20px; text-align: center;">
                <h1 style="margin: 0; font-size: 28px;">🎫 AI Ticket System</h1>
                <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Intelligent Support & Issue Management</p>
            </div>
            
            <!-- Main Content -->
            <div style="padding: 40px 30px;">
                
                <h2 style="color: #4caf50; margin-bottom: 20px; font-size: 24px;">✅ HTML Email Test Successful!</h2>
                
                <p style="font-size: 16px; line-height: 1.6; color: #333; margin-bottom: 20px;">
                    Hello <strong>Rishu</strong>,
                </p>
                
                <p style="font-size: 16px; line-height: 1.6; color: #333; margin-bottom: 30px;">
                    This is a test email to verify that HTML email formatting is working correctly in your AI Ticket System. 
                    If you can see this email with proper styling, colors, and formatting, then the email system is working perfectly!
                </p>
                
                <!-- Ticket Details Box -->
                <div style="background-color: #f8f9fa; border-left: 4px solid #1976d2; padding: 20px; margin: 30px 0; border-radius: 5px;">
                    <h3 style="margin: 0 0 15px 0; color: #1976d2; font-size: 18px;">📋 Test Ticket Details</h3>
                    <p style="margin: 5px 0;"><strong>Ticket ID:</strong> #HTML-TEST-001</p>
                    <p style="margin: 5px 0;"><strong>Title:</strong> HTML Email Formatting Test</p>
                    <p style="margin: 5px 0;"><strong>Priority:</strong> <span style="color: #ff9800; font-weight: bold; background-color: rgba(255, 152, 0, 0.1); padding: 4px 8px; border-radius: 12px;">HIGH</span></p>
                    <p style="margin: 5px 0;"><strong>Status:</strong> <span style="color: #4caf50; font-weight: bold; background-color: rgba(76, 175, 80, 0.1); padding: 4px 8px; border-radius: 12px;">TESTING</span></p>
                </div>
                
                <!-- Features List -->
                <h3 style="color: #333; margin: 30px 0 15px 0;">🚀 Email Features Working:</h3>
                <ul style="padding-left: 20px; color: #333; line-height: 1.8;">
                    <li>✅ <strong>Professional HTML styling</strong></li>
                    <li>✅ <strong>Branded header with AI Ticket System theme</strong></li>
                    <li>✅ <strong>Color-coded status and priority indicators</strong></li>
                    <li>✅ <strong>Responsive design for all email clients</strong></li>
                    <li>✅ <strong>Clear call-to-action buttons</strong></li>
                    <li>✅ <strong>Professional typography and spacing</strong></li>
                </ul>
                
                <!-- Action Button -->
                <div style="text-align: center; margin: 40px 0;">
                    <a href="http://localhost:3000/admin" 
                       style="background-color: #1976d2; 
                              color: white; 
                              padding: 15px 30px; 
                              text-decoration: none; 
                              border-radius: 5px; 
                              font-weight: bold; 
                              font-size: 16px;
                              display: inline-block;
                              transition: background-color 0.3s;">
                        View Admin Dashboard
                    </a>
                </div>
                
                <!-- Success Message -->
                <div style="background-color: #e8f5e8; 
                           border: 1px solid #4caf50; 
                           border-radius: 5px; 
                           padding: 20px; 
                           margin: 30px 0; 
                           text-align: center;">
                    <h4 style="color: #2e7d32; margin: 0 0 10px 0;">🎉 Email System Ready!</h4>
                    <p style="color: #2e7d32; margin: 0; font-size: 14px;">
                        Your AI Ticket System email notifications are now properly formatted and ready for production use.
                    </p>
                </div>
                
            </div>
            
            <!-- Footer -->
            <div style="background-color: #f8f9fa; 
                       padding: 30px; 
                       text-align: center; 
                       border-top: 1px solid #e0e0e0; 
                       color: #666; 
                       font-size: 14px;">
                <p style="margin: 0 0 10px 0;">This is an automated message from AI Ticket System.</p>
                <p style="margin: 0; font-size: 12px; opacity: 0.8;">
                    © 2025 AI Ticket System - Intelligent Support & Issue Management
                </p>
            </div>
            
        </div>
        
    </body>
    </html>
    """
    
    # Send the test email
    print(f"📤 Sending HTML test email to: {test_email}")
    
    try:
        success = await send_email(
            to_email=test_email,
            subject="🧪 HTML Email Test - AI Ticket System",
            body=html_content,
            is_html=True
        )
        
        if success:
            print("✅ HTML email sent successfully!")
            print("\n📧 Check your Mailtrap inbox:")
            print("   1. Look for email: '🧪 HTML Email Test - AI Ticket System'")
            print("   2. Click on the email")
            print("   3. Click on 'HTML' tab to see rendered version")
            print("   4. Verify professional styling and formatting")
            
            print("\n🎨 You should see:")
            print("   ✅ Blue header with white text")
            print("   ✅ Properly formatted content sections") 
            print("   ✅ Color-coded priority/status badges")
            print("   ✅ Professional action button")
            print("   ✅ Clean footer section")
            
        else:
            print("❌ Failed to send HTML email")
            
    except Exception as e:
        print(f"❌ Error sending email: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    try:
        asyncio.run(test_html_email())
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
