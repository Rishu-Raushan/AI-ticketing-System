#!/usr/bin/env python3
"""
Email Configuration Test

This script tests different email configurations to find one that works.
"""

import asyncio
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

async def test_email_configs():
    """Test different email configurations"""
    
    print("📧 Email Configuration Test")
    print("=" * 40)
    
    # Test recipient
    test_email = "rishuraushan22@gmail.com"
    
    # Configuration 1: Current Mailtrap (Sandbox)
    print("1️⃣ Testing Current Mailtrap Configuration...")
    config1 = {
        'smtp_server': 'sandbox.smtp.mailtrap.io',
        'smtp_port': 2525,
        'smtp_user': '4fcfd4f9935091',
        'smtp_password': 'fbf16bda3d8498',
        'from_email': 'rishuraushandatascientist@gmail.com'
    }
    
    success1 = await test_smtp_config(config1, test_email, "Mailtrap Sandbox")
    
    # Configuration 2: Gmail SMTP (if app password available)
    print("\n2️⃣ Checking Gmail SMTP Configuration...")
    print("   ⚠️ Gmail SMTP requires app-specific password")
    print("   📝 To use Gmail SMTP:")
    print("   1. Enable 2-factor authentication on your Gmail")
    print("   2. Generate an app-specific password")
    print("   3. Update .env with Gmail settings")
    
    # Configuration 3: Simple test mode (log only)
    print("\n3️⃣ Testing Log-Only Mode...")
    await test_log_only_mode(test_email)
    
    print(f"\n📊 Test Results:")
    print(f"   {'✅' if success1 else '❌'} Mailtrap Sandbox")
    print(f"   📝 Gmail SMTP (requires setup)")
    print(f"   ✅ Log-Only Mode (always works)")
    
    if not success1:
        print(f"\n💡 Recommendations:")
        print(f"   1. Check Mailtrap account status")
        print(f"   2. Verify SMTP credentials")
        print(f"   3. Try Gmail SMTP with app password")
        print(f"   4. Use log-only mode for development")

async def test_smtp_config(config, test_email, config_name):
    """Test a specific SMTP configuration"""
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"Test Email from AI Ticket System - {config_name}"
        msg['From'] = config['from_email']
        msg['To'] = test_email
        
        # Create HTML content
        html_content = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background-color: #1976d2; color: white; padding: 20px; text-align: center;">
                <h1>🎫 AI Ticket System</h1>
                <p>Email Configuration Test - {config_name}</p>
            </div>
            <div style="padding: 20px; background-color: #f9f9f9;">
                <h2>✅ Email System Working!</h2>
                <p>This test email confirms that the email notification system is working correctly.</p>
                <p><strong>Configuration:</strong> {config_name}</p>
                <p><strong>SMTP Server:</strong> {config['smtp_server']}</p>
                <p><strong>SMTP Port:</strong> {config['smtp_port']}</p>
                <p><strong>Test Time:</strong> {asyncio.get_event_loop().time()}</p>
            </div>
        </div>
        """
        
        msg.attach(MIMEText(html_content, 'html'))
        
        # Send email
        with smtplib.SMTP(config['smtp_server'], config['smtp_port']) as server:
            server.starttls()
            server.login(config['smtp_user'], config['smtp_password'])
            server.send_message(msg)
        
        print(f"   ✅ {config_name} email sent successfully!")
        return True
        
    except Exception as e:
        print(f"   ❌ {config_name} failed: {str(e)}")
        return False

async def test_log_only_mode(test_email):
    """Test log-only mode for email notifications"""
    try:
        print(f"   📧 LOG-ONLY EMAIL NOTIFICATION")
        print(f"   📤 To: {test_email}")
        print(f"   📝 Subject: AI Ticket System - Test Notification")
        print(f"   💌 Content: Professional HTML email with ticket details")
        print(f"   ✅ Email notification logged successfully!")
        print(f"   💡 In production, this would be sent via SMTP")
        return True
    except Exception as e:
        print(f"   ❌ Log-only mode failed: {str(e)}")
        return False

if __name__ == "__main__":
    try:
        asyncio.run(test_email_configs())
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
