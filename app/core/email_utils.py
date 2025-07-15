import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import asyncio
from typing import Optional

async def send_email(to_email: str, subject: str, body: str, is_html: bool = True) -> bool:
    """
    Send an email asynchronously.
    
    Args:
        to_email: Recipient's email address
        subject: Email subject
        body: Email body content (HTML or plain text)
        is_html: Whether the body contains HTML content
    
    Returns:
        bool: True if email was sent successfully, False otherwise
    """
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.example.com')
    smtp_port = int(os.getenv('SMTP_PORT', 587))
    smtp_user = os.getenv('SMTP_USER', 'your@email.com')
    smtp_password = os.getenv('SMTP_PASSWORD', 'yourpassword')
    from_email = os.getenv('FROM_EMAIL', smtp_user)

    # Create message - use simple MIMEText for better compatibility
    if is_html:
        # Create HTML email with proper DOCTYPE and structure
        html_body = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0;">
{body}
</body>
</html>"""
        msg = MIMEText(html_body, 'html', 'utf-8')
    else:
        # Plain text email
        msg = MIMEText(body, 'plain', 'utf-8')
    
    msg['Subject'] = subject
    msg['From'] = from_email
    msg['To'] = to_email
    
    try:
        # Run email sending in a thread pool to avoid blocking
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            None, 
            _send_email_sync, 
            smtp_server, 
            smtp_port, 
            smtp_user, 
            smtp_password, 
            from_email, 
            to_email, 
            msg.as_string()
        )
        return True
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
        return False

def _send_email_sync(
    smtp_server: str, 
    smtp_port: int, 
    smtp_user: str, 
    smtp_password: str,
    from_email: str,
    to_email: str,
    message: str
) -> None:
    """Synchronous function to actually send the email, designed to be called from run_in_executor"""
    try:
        print(f"[EMAIL] Connecting to SMTP server: {smtp_server}:{smtp_port}")
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            print(f"[EMAIL] Starting TLS...")
            server.starttls()
            print(f"[EMAIL] Logging in with user: {smtp_user}")
            server.login(smtp_user, smtp_password)
            print(f"[EMAIL] Sending email from {from_email} to {to_email}")
            
            # Debug: Show first part of the message
            print(f"[EMAIL] Message preview (first 200 chars):")
            print(message[:200] + "...")
            
            server.sendmail(from_email, [to_email], message)
            print(f"[EMAIL] ✅ Email sent successfully!")
    except Exception as e:
        print(f"[EMAIL] ❌ Error sending email: {e}")
        raise
