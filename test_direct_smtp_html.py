#!/usr/bin/env python3
"""
Direct SMTP test to verify HTML email sending
"""

import smtplib
import os
from email.mime.text import MIMEText

def test_direct_smtp_html():
    """Test HTML email directly via SMTP"""
    
    print("🔧 Direct SMTP HTML Email Test")
    print("=" * 40)
    
    # SMTP settings from .env
    smtp_server = "sandbox.smtp.mailtrap.io"
    smtp_port = 2525
    smtp_user = "4fcfd4f9935091"
    smtp_password = "fbf16bda3d8498"
    from_email = "rishuraushandatascientist@gmail.com"
    to_email = "test@example.com"
    
    # Simple HTML content
    html_content = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>HTML Test</title>
</head>
<body style="font-family: Arial, sans-serif; margin: 0; padding: 20px;">
    <div style="background-color: #1976d2; color: white; padding: 20px; text-align: center; border-radius: 8px;">
        <h1 style="margin: 0;">🎫 AI Ticket System</h1>
        <p style="margin: 5px 0 0 0;">Direct HTML Test</p>
    </div>
    <div style="background-color: white; padding: 30px; margin: 20px 0; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
        <h2 style="color: #4caf50;">✅ HTML Email Test</h2>
        <p>This is a <strong>direct SMTP test</strong> for HTML email rendering.</p>
        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
            <p><strong>Test Status:</strong> <span style="color: #2196f3;">Active</span></p>
            <p><strong>Method:</strong> Direct SMTP with MIMEText HTML</p>
        </div>
        <div style="text-align: center; margin: 30px 0;">
            <a href="http://localhost:3000" style="background-color: #1976d2; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">Test Button</a>
        </div>
    </div>
</body>
</html>"""
    
    try:
        # Create HTML message
        msg = MIMEText(html_content, 'html', 'utf-8')
        msg['Subject'] = "🧪 Direct SMTP HTML Test"
        msg['From'] = from_email
        msg['To'] = to_email
        
        print(f"📧 Connecting to {smtp_server}:{smtp_port}")
        
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            print("🔐 Starting TLS...")
            server.starttls()
            
            print(f"👤 Logging in as {smtp_user}")
            server.login(smtp_user, smtp_password)
            
            print(f"📤 Sending email from {from_email} to {to_email}")
            
            # Show email headers
            print("\n📋 Email Headers:")
            for key, value in msg.items():
                print(f"  {key}: {value}")
            
            print(f"\n📝 Content-Type: {msg.get_content_type()}")
            print(f"📏 Message size: {len(msg.as_string())} bytes")
            
            # Send the email
            text = msg.as_string()
            server.sendmail(from_email, [to_email], text)
            
            print("\n✅ Direct SMTP HTML email sent successfully!")
            print("\n📋 Next Steps:")
            print("1. Check your Mailtrap inbox")
            print("2. Look for: 'Direct SMTP HTML Test'")
            print("3. Verify HTML rendering in the email")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_direct_smtp_html()
