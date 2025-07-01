import smtplib
from email.mime.text import MIMEText
import os
import asyncio
from typing import Optional

async def send_email(to_email: str, subject: str, body: str) -> bool:
    """
    Send an email asynchronously.
    
    Args:
        to_email: Recipient's email address
        subject: Email subject
        body: Email body content
    
    Returns:
        bool: True if email was sent successfully, False otherwise
    """
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.example.com')
    smtp_port = int(os.getenv('SMTP_PORT', 587))
    smtp_user = os.getenv('SMTP_USER', 'your@email.com')
    smtp_password = os.getenv('SMTP_PASSWORD', 'yourpassword')
    from_email = os.getenv('FROM_EMAIL', smtp_user)

    # Create message
    msg = MIMEText(body)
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
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.sendmail(from_email, [to_email], message)
    except Exception as e:
        print(f"Error sending email: {e}")
        raise
