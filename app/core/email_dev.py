"""
Development Email Service - Logs emails instead of sending

This service logs email notifications to the console for development/testing.
Perfect for testing the email notification system without SMTP setup.
"""

import os
from typing import Optional
from datetime import datetime

class DevelopmentEmailService:
    """Email service that logs emails to console for development"""
    
    @staticmethod
    def log_email(to_email: str, subject: str, content: str, email_type: str = "notification"):
        """Log email details to console instead of sending"""
        
        print("\n" + "="*80)
        print(f"📧 EMAIL NOTIFICATION [{email_type.upper()}]")
        print("="*80)
        print(f"📤 To: {to_email}")
        print(f"📝 Subject: {subject}")
        print(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("-"*80)
        
        # Show content preview (first few lines)
        content_lines = content.split('\n')
        preview_lines = []
        for line in content_lines:
            clean_line = line.strip()
            if clean_line and not clean_line.startswith('<'):
                preview_lines.append(clean_line)
                if len(preview_lines) >= 5:  # Show first 5 content lines
                    break
        
        if preview_lines:
            print("💌 Content Preview:")
            for line in preview_lines:
                print(f"   {line}")
        
        print("-"*80)
        print("✅ Email notification logged successfully!")
        print("💡 In production, this would be sent via SMTP")
        print("="*80)

async def send_email_dev(to_email: str, subject: str, body: str) -> bool:
    """Development email function that logs instead of sending"""
    try:
        DevelopmentEmailService.log_email(
            to_email=to_email,
            subject=subject,
            content=body,
            email_type="development"
        )
        return True
    except Exception as e:
        print(f"❌ Error logging email: {str(e)}")
        return False

# Override the email function for development
if os.getenv('EMAIL_MODE', 'development') == 'development':
    print("🔧 Using development email mode - emails will be logged to console")
    
    # Monkey patch the email function
    import app.core.email_utils
    app.core.email_utils.send_email = send_email_dev
