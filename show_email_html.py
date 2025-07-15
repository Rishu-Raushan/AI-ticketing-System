#!/usr/bin/env python3
"""
Show the actual HTML content that would be sent in emails
"""

import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.email_service_enhanced import EmailNotificationService

def show_html_email_content():
    """Generate and display the HTML content that would be sent"""
    
    print("🎨 AI Ticket System - HTML Email Content Preview")
    print("=" * 60)
    
    # Get the email template content
    header = EmailNotificationService._get_email_template_header()
    footer = EmailNotificationService._get_email_template_footer()
    
    # Create a sample ticket creation email content
    ticket_id = "SAMPLE123"
    user_name = "John Doe"
    title = "Login Authentication Issue"
    moderator_name = "Sarah Johnson"
    
    html_content = f"""
    {header}
    
    <h2 style="color: #4caf50; margin-bottom: 20px;">✅ Your Ticket Has Been Created</h2>
    
    <p>Hello <strong>{user_name}</strong>,</p>
    
    <p>Your support ticket has been successfully created and assigned to <strong>{moderator_name}</strong>.</p>
    
    <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
        <h3 style="margin-top: 0; color: #333;">Ticket Details</h3>
        <p><strong>Ticket ID:</strong> #{ticket_id}</p>
        <p><strong>Title:</strong> {title}</p>
        <p><strong>Status:</strong> <span style="color: #2196f3; font-weight: bold;">Open</span></p>
        <p><strong>Assigned to:</strong> {moderator_name}</p>
    </div>
    
    <div style="background-color: #e8f5e8; padding: 15px; border-radius: 5px; margin: 20px 0;">
        <p style="margin: 0; color: #2e7d32;">
            📧 You will receive email updates when there are changes to your ticket or when our team responds.
        </p>
    </div>
    
    <div style="text-align: center; margin: 30px 0;">
        <a href="http://localhost:3000/ticket/{ticket_id}" style="background-color: #1976d2; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">
            View Ticket Details
        </a>
    </div>
    
    {footer}
    """
    
    # Create the complete HTML email structure that would be sent
    complete_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>✅ Ticket Created Successfully - #{ticket_id}</title>
</head>
<body style="margin: 0; padding: 0;">
{html_content}
</body>
</html>"""
    
    print("📧 Complete HTML Email Content:")
    print("-" * 60)
    print(complete_html)
    print("-" * 60)
    
    # Save to file for easy viewing
    with open("sample_email.html", "w", encoding="utf-8") as f:
        f.write(complete_html)
    
    print("\n✅ HTML email content generated!")
    print(f"📄 Saved to: sample_email.html")
    print("\n📋 Key Features of the HTML Email:")
    print("  🎨 Professional branding with AI Ticket System theme")
    print("  📱 Responsive design with inline CSS")
    print("  🔗 Interactive button with hover styling")
    print("  📊 Structured information boxes")
    print("  ✅ Color-coded status indicators")
    print("  🎯 Call-to-action elements")
    
    print("\n🔧 Email Utility Configuration:")
    print("  📤 Uses MIMEText with 'html' content type")
    print("  🌐 Includes DOCTYPE and proper HTML structure")
    print("  📧 Sets correct Content-Type headers")
    print("  🔤 UTF-8 encoding for international characters")
    
    print("\n🎯 Expected Result in Email Client:")
    print("  - Header with blue background and white text")
    print("  - Formatted ticket details in a gray box")
    print("  - Green success message highlighting")
    print("  - Blue 'View Ticket Details' button")
    print("  - Professional footer with company info")
    
    print("\n💡 The HTML email format has been fixed with:")
    print("  1. Simple MIMEText approach instead of MIMEMultipart")
    print("  2. Proper DOCTYPE and HTML structure")
    print("  3. Inline CSS for maximum compatibility")
    print("  4. Correct Content-Type headers")

if __name__ == "__main__":
    show_html_email_content()
