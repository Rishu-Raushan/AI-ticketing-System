#!/usr/bin/env python3
"""
Fix HTML email rendering issue - test and verify email format
"""

import asyncio
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

async def test_html_email_format():
    """Test different email formats to see which one works with Mailtrap"""
    
    # Test data
    to_email = "test@example.com"
    subject = "HTML Email Test"
    html_body = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test Email</title>
        <meta charset="UTF-8">
    </head>
    <body style="font-family: Arial, sans-serif; margin: 0; padding: 20px;">
        <div style="background-color: #1976d2; color: white; padding: 20px; text-align: center;">
            <h1 style="margin: 0;">🎫 AI Ticket System</h1>
            <p style="margin: 5px 0 0 0;">Test HTML Email</p>
        </div>
        <div style="background-color: white; padding: 30px;">
            <h2 style="color: #4caf50;">HTML Email Test</h2>
            <p>This is a <strong>test</strong> to verify HTML email rendering.</p>
            <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <p><strong>Test Details:</strong></p>
                <ul>
                    <li>Format: HTML</li>
                    <li>Status: <span style="color: #2196f3; font-weight: bold;">Testing</span></li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    """

    # Method 1: Simple MIMEText with HTML
    print("Testing Method 1: Simple MIMEText with HTML...")
    msg1 = MIMEText(html_body, 'html', 'utf-8')
    msg1['Subject'] = f"{subject} - Method 1"
    msg1['From'] = os.getenv('FROM_EMAIL', 'test@example.com')
    msg1['To'] = to_email
    
    print("Method 1 message structure:")
    print("Content-Type:", msg1.get_content_type())
    print("Content Headers:", dict(msg1.items()))
    print("---")

    # Method 2: MIMEMultipart with alternative
    print("Testing Method 2: MIMEMultipart alternative...")
    msg2 = MIMEMultipart('alternative')
    msg2['Subject'] = f"{subject} - Method 2"
    msg2['From'] = os.getenv('FROM_EMAIL', 'test@example.com')
    msg2['To'] = to_email
    
    html_part = MIMEText(html_body, 'html', 'utf-8')
    msg2.attach(html_part)
    
    print("Method 2 message structure:")
    print("Main Content-Type:", msg2.get_content_type())
    print("Main Headers:", dict(msg2.items()))
    print("Part Content-Type:", html_part.get_content_type())
    print("---")

    # Method 3: MIMEMultipart mixed with explicit headers
    print("Testing Method 3: MIMEMultipart mixed with explicit headers...")
    msg3 = MIMEMultipart()
    msg3['Subject'] = f"{subject} - Method 3"
    msg3['From'] = os.getenv('FROM_EMAIL', 'test@example.com')
    msg3['To'] = to_email
    msg3['Content-Type'] = 'text/html; charset=utf-8'
    
    html_part3 = MIMEText(html_body, 'html', 'utf-8')
    msg3.attach(html_part3)
    
    print("Method 3 message structure:")
    print("Main Content-Type:", msg3.get_content_type())
    print("Main Headers:", dict(msg3.items()))
    print("---")
    
    # Test sending Method 1 (simplest approach)
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.mailtrap.io')
    smtp_port = int(os.getenv('SMTP_PORT', 587))
    smtp_user = os.getenv('SMTP_USER')
    smtp_password = os.getenv('SMTP_PASSWORD')
    from_email = os.getenv('FROM_EMAIL', smtp_user)
    
    if smtp_user and smtp_password:
        try:
            print(f"Attempting to send HTML email using Method 1...")
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                
                # Send using Method 1 (simplest)
                text = msg1.as_string()
                print(f"Email message preview (first 500 chars):")
                print(text[:500])
                print("...")
                
                server.sendmail(from_email, [to_email], text)
                print("✅ HTML email sent successfully using Method 1!")
                
        except Exception as e:
            print(f"❌ Error sending email: {str(e)}")
    else:
        print("⚠️  SMTP credentials not found. Please check .env file.")
        print("⚠️  Showing email structure analysis only.")

if __name__ == "__main__":
    asyncio.run(test_html_email_format())
