"""
Enhanced Email Notification Service for AI Ticket System

This module provides comprehensive email notifications for all ticket-related activities:
1. Ticket creation notifications
2. Assignment notifications  
3. Comment/solution notifications
4. Attachment notifications
5. Status update notifications
"""

from typing import Optional, List, Dict, Any
from app.core.email_utils import send_email
from app.services.user_service import get_user_by_id, get_all_users
from app.core.database import db
from bson import ObjectId
from datetime import datetime

class EmailNotificationService:
    """Centralized email notification service for the ticket system"""
    
    @staticmethod
    def _get_all_admins():
        """Get all admin users"""
        try:
            users = list(get_all_users())
            return [user for user in users if user.get('is_admin', False)]
        except Exception as e:
            print(f"Error getting admins: {str(e)}")
            return []
    
    @staticmethod
    def _get_email_template_header():
        """Common email header for all notifications"""
        return """
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background-color: #f9f9f9; padding: 20px;">
            <div style="background-color: #1976d2; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0;">
                <h1 style="margin: 0; font-size: 24px;">🎫 AI Ticket System</h1>
                <p style="margin: 5px 0 0 0; opacity: 0.9;">Intelligent Support & Issue Management</p>
            </div>
            <div style="background-color: white; padding: 30px; border-radius: 0 0 8px 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
        """
    
    @staticmethod
    def _get_email_template_footer():
        """Common email footer for all notifications"""
        return """
            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; text-align: center; color: #666; font-size: 12px;">
                <p>This is an automated message from AI Ticket System.</p>
                <p>Please do not reply to this email.</p>
            </div>
            </div>
        </div>
        """
    
    @staticmethod
    def _get_priority_color(priority: str) -> str:
        """Get color for priority display"""
        colors = {
            'critical': '#f44336',
            'high': '#ff9800', 
            'medium': '#2196f3',
            'low': '#4caf50'
        }
        return colors.get(priority.lower(), '#666')

    @staticmethod
    async def send_ticket_created_to_user(ticket_id: str, user_email: str, user_name: str, title: str, moderator_name: Optional[str] = None):
        """Send email to user when their ticket is created"""
        try:
            subject = f"✅ Ticket Created Successfully - #{ticket_id}"
            
            assignment_text = f"and assigned to <strong>{moderator_name}</strong>" if moderator_name else "and is being reviewed for assignment"
            
            html_content = f"""
            {EmailNotificationService._get_email_template_header()}
            
            <h2 style="color: #4caf50; margin-bottom: 20px;">✅ Your Ticket Has Been Created</h2>
            
            <p>Hello <strong>{user_name}</strong>,</p>
            
            <p>Your support ticket has been successfully created {assignment_text}.</p>
            
            <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #333;">Ticket Details</h3>
                <p><strong>Ticket ID:</strong> #{ticket_id}</p>
                <p><strong>Title:</strong> {title}</p>
                <p><strong>Status:</strong> <span style="color: #2196f3; font-weight: bold;">Open</span></p>
                {f'<p><strong>Assigned to:</strong> {moderator_name}</p>' if moderator_name else '<p><strong>Status:</strong> Awaiting assignment</p>'}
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
            
            {EmailNotificationService._get_email_template_footer()}
            """
            
            await send_email(user_email, subject, html_content)
            print(f"✅ Ticket creation email sent to user: {user_email}")
            
        except Exception as e:
            print(f"❌ Error sending ticket creation email to user: {str(e)}")

    @staticmethod
    async def send_ticket_assigned_to_moderator(ticket_id: str, moderator_email: str, moderator_name: str, title: str, user_name: str, priority: str = "medium"):
        """Send email to moderator when a ticket is assigned to them"""
        try:
            subject = f"🎯 New Ticket Assigned - #{ticket_id}"
            priority_color = EmailNotificationService._get_priority_color(priority)
            
            html_content = f"""
            {EmailNotificationService._get_email_template_header()}
            
            <h2 style="color: #ff9800; margin-bottom: 20px;">🎯 New Ticket Assigned to You</h2>
            
            <p>Hello <strong>{moderator_name}</strong>,</p>
            
            <p>A new support ticket has been assigned to you and requires your attention.</p>
            
            <div style="background-color: #fff3e0; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #ff9800;">
                <h3 style="margin-top: 0; color: #333;">Ticket Details</h3>
                <p><strong>Ticket ID:</strong> #{ticket_id}</p>
                <p><strong>Title:</strong> {title}</p>
                <p><strong>Created by:</strong> {user_name}</p>
                <p><strong>Priority:</strong> <span style="color: {priority_color}; font-weight: bold; text-transform: uppercase;">{priority}</span></p>
                <p><strong>Status:</strong> <span style="color: #2196f3; font-weight: bold;">Open - Awaiting Response</span></p>
            </div>
            
            <div style="background-color: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <p style="margin: 0; color: #1565c0;">
                    💡 <strong>Next Steps:</strong> Please review the ticket details and provide your expert solution or initial response.
                </p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="http://localhost:3000/ticket/{ticket_id}" style="background-color: #ff9800; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                    View & Respond to Ticket
                </a>
            </div>
            
            {EmailNotificationService._get_email_template_footer()}
            """
            
            await send_email(moderator_email, subject, html_content)
            print(f"✅ Assignment email sent to moderator: {moderator_email}")
            
        except Exception as e:
            print(f"❌ Error sending assignment email to moderator: {str(e)}")

    @staticmethod
    async def send_ticket_created_to_admin(ticket_id: str, title: str, user_name: str, moderator_name: Optional[str] = None):
        """Send email to all admins when a new ticket is created"""
        try:
            admins = EmailNotificationService._get_all_admins()
            if not admins:
                print("⚠️ No admins found to notify")
                return
                
            subject = f"📋 New Ticket Created - #{ticket_id}"
            
            if moderator_name:
                assignment_status = f"<span style='color: #4caf50; font-weight: bold;'>✅ Assigned to {moderator_name}</span>"
                action_needed = "No action required - ticket has been automatically assigned."
            else:
                assignment_status = "<span style='color: #f44336; font-weight: bold;'>❌ Unassigned</span>"
                action_needed = "<strong>⚠️ ACTION REQUIRED:</strong> Please review and assign this ticket to an appropriate moderator."
            
            for admin in admins:
                admin_email = admin.get('email')
                admin_name = admin.get('username', 'Admin')
                
                if not admin_email:
                    continue
                    
                html_content = f"""
                {EmailNotificationService._get_email_template_header()}
                
                <h2 style="color: #1976d2; margin-bottom: 20px;">📋 New Ticket Notification</h2>
                
                <p>Hello <strong>{admin_name}</strong>,</p>
                
                <p>A new support ticket has been created in the system.</p>
                
                <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="margin-top: 0; color: #333;">Ticket Information</h3>
                    <p><strong>Ticket ID:</strong> #{ticket_id}</p>
                    <p><strong>Title:</strong> {title}</p>
                    <p><strong>Created by:</strong> {user_name}</p>
                    <p><strong>Assignment Status:</strong> {assignment_status}</p>
                </div>
                
                <div style="background-color: {'#fff3e0' if not moderator_name else '#e8f5e8'}; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 0; color: {'#ef6c00' if not moderator_name else '#2e7d32'};">
                        {action_needed}
                    </p>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="http://localhost:3000/admin" style="background-color: #1976d2; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                        View Admin Dashboard
                    </a>
                </div>
                
                {EmailNotificationService._get_email_template_footer()}
                """
                
                await send_email(admin_email, subject, html_content)
                print(f"✅ Admin notification sent to: {admin_email}")
                
        except Exception as e:
            print(f"❌ Error sending admin notification: {str(e)}")

    @staticmethod
    async def send_moderator_response_to_user(ticket_id: str, user_email: str, user_name: str, moderator_name: str, response_text: str, is_solution: bool = False):
        """Send email to user when moderator adds a comment or solution"""
        try:
            response_type = "Expert Solution" if is_solution else "Response"
            subject = f"💬 New {response_type} from {moderator_name} - Ticket #{ticket_id}"
            
            html_content = f"""
            {EmailNotificationService._get_email_template_header()}
            
            <h2 style="color: #4caf50; margin-bottom: 20px;">💬 New {response_type} on Your Ticket</h2>
            
            <p>Hello <strong>{user_name}</strong>,</p>
            
            <p><strong>{moderator_name}</strong> has provided a {response_type.lower()} to your ticket <strong>#{ticket_id}</strong>.</p>
            
            <div style="background-color: #e8f5e8; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #4caf50;">
                <h3 style="color: #2e7d32; margin: 0 0 15px 0;">{'🎯 Expert Solution' if is_solution else '💬 Moderator Response'}</h3>
                <div style="background-color: white; padding: 15px; border-radius: 5px; border-left: 3px solid #4caf50;">
                    {response_text}
                </div>
            </div>
            
            <div style="background-color: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <p style="margin: 0; color: #1565c0;">
                    💡 You can reply with follow-up questions or provide additional information if needed.
                </p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="http://localhost:3000/ticket/{ticket_id}" style="background-color: #4caf50; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                    View Full Conversation
                </a>
            </div>
            
            {EmailNotificationService._get_email_template_footer()}
            """
            
            await send_email(user_email, subject, html_content)
            print(f"✅ Moderator response email sent to user: {user_email}")
            
        except Exception as e:
            print(f"❌ Error sending moderator response email: {str(e)}")

    @staticmethod
    async def send_user_comment_to_moderator(ticket_id: str, moderator_email: str, moderator_name: str, user_name: str, comment_text: str, has_attachment: bool = False):
        """Send email to moderator when user adds a comment or attachment"""
        try:
            attachment_text = " and attachment" if has_attachment else ""
            subject = f"📝 User Update on Ticket #{ticket_id} - {user_name}"
            
            html_content = f"""
            {EmailNotificationService._get_email_template_header()}
            
            <h2 style="color: #2196f3; margin-bottom: 20px;">📝 User Update on Your Assigned Ticket</h2>
            
            <p>Hello <strong>{moderator_name}</strong>,</p>
            
            <p><strong>{user_name}</strong> has added a new comment{attachment_text} to ticket <strong>#{ticket_id}</strong> that you're managing.</p>
            
            <div style="background-color: #e3f2fd; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #2196f3;">
                <h3 style="color: #1565c0; margin: 0 0 15px 0;">💬 User Comment</h3>
                <div style="background-color: white; padding: 15px; border-radius: 5px; border-left: 3px solid #2196f3;">
                    {comment_text}
                </div>
            </div>
            
            {f'''<div style="background-color: #fff3e0; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <p style="margin: 0; color: #ef6c00;">
                    📎 <strong>Note:</strong> This update includes an attachment. Please check the ticket for file details.
                </p>
            </div>''' if has_attachment else ''}
            
            <div style="background-color: #f3e5f5; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <p style="margin: 0; color: #7b1fa2;">
                    🔔 <strong>Action Required:</strong> Please review the user's update and provide your response.
                </p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="http://localhost:3000/ticket/{ticket_id}" style="background-color: #2196f3; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                    Respond to User
                </a>
            </div>
            
            {EmailNotificationService._get_email_template_footer()}
            """
            
            await send_email(moderator_email, subject, html_content)
            print(f"✅ User comment notification sent to moderator: {moderator_email}")
            
        except Exception as e:
            print(f"❌ Error sending user comment notification: {str(e)}")

    @staticmethod
    async def send_status_update_notification(ticket_id: str, user_email: str, user_name: str, new_status: str, moderator_name: str):
        """Send email to user when ticket status is updated"""
        try:
            status_colors = {
                'open': '#2196f3',
                'in_progress': '#ff9800', 
                'closed': '#4caf50',
                'resolved': '#4caf50'
            }
            
            status_color = status_colors.get(new_status.lower(), '#666')
            subject = f"📊 Ticket Status Updated - #{ticket_id}"
            
            html_content = f"""
            {EmailNotificationService._get_email_template_header()}
            
            <h2 style="color: {status_color}; margin-bottom: 20px;">📊 Ticket Status Update</h2>
            
            <p>Hello <strong>{user_name}</strong>,</p>
            
            <p><strong>{moderator_name}</strong> has updated the status of your ticket <strong>#{ticket_id}</strong>.</p>
            
            <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0; text-align: center;">
                <h3 style="margin: 0 0 10px 0; color: #333;">Status Update</h3>
                <p style="margin: 0; font-size: 18px;">
                    <span style="color: {status_color}; font-weight: bold; text-transform: uppercase; background-color: rgba(33, 150, 243, 0.1); padding: 8px 16px; border-radius: 20px;">
                        {new_status}
                    </span>
                </p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="http://localhost:3000/ticket/{ticket_id}" style="background-color: {status_color}; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                    View Ticket Details
                </a>
            </div>
            
            {EmailNotificationService._get_email_template_footer()}
            """
            
            await send_email(user_email, subject, html_content)
            print(f"✅ Status update email sent to user: {user_email}")
            
        except Exception as e:
            print(f"❌ Error sending status update email: {str(e)}")


# Helper functions for easy integration with existing code
async def notify_ticket_created(ticket_id: str, user_id: str, title: str, moderator_id: Optional[str] = None):
    """Comprehensive notification when a ticket is created"""
    try:
        # Get user details
        user = get_user_by_id(user_id) if user_id else None
        if not user:
            print(f"❌ User not found for ID: {user_id}")
            return
            
        user_email = user.get('email')
        user_name = user.get('username', 'User')
        
        if not user_email:
            print(f"❌ No email found for user: {user_name}")
            return
        
        # Get moderator details if assigned
        moderator_name = None
        moderator_email = None
        if moderator_id:
            moderator = get_user_by_id(moderator_id)
            if moderator:
                moderator_name = moderator.get('username', 'Moderator')
                moderator_email = moderator.get('email')
        
        # Send notifications
        await EmailNotificationService.send_ticket_created_to_user(
            ticket_id, user_email, user_name, title, moderator_name
        )
        
        if moderator_email and moderator_name:
            await EmailNotificationService.send_ticket_assigned_to_moderator(
                ticket_id, moderator_email, moderator_name, title, user_name
            )
        
        await EmailNotificationService.send_ticket_created_to_admin(
            ticket_id, title, user_name, moderator_name
        )
        
        print(f"✅ All ticket creation notifications sent for ticket #{ticket_id}")
        
    except Exception as e:
        print(f"❌ Error in notify_ticket_created: {str(e)}")

async def notify_moderator_response(ticket_id: str, user_id: str, moderator_id: str, response_text: str, is_solution: bool = False):
    """Notify user when moderator responds"""
    try:
        if not user_id:
            print("❌ No user ID provided")
            return
            
        user = get_user_by_id(user_id)
        moderator = get_user_by_id(moderator_id) if moderator_id else None
        
        if not user or not moderator:
            print(f"❌ User or moderator not found")
            return
            
        user_email = user.get('email')
        user_name = user.get('username', 'User')
        moderator_name = moderator.get('username', 'Moderator')
        
        if user_email:
            await EmailNotificationService.send_moderator_response_to_user(
                ticket_id, user_email, user_name, moderator_name, response_text, is_solution
            )
            
    except Exception as e:
        print(f"❌ Error in notify_moderator_response: {str(e)}")

async def notify_user_comment(ticket_id: str, moderator_id: str, user_id: str, comment_text: str, has_attachment: bool = False):
    """Notify moderator when user comments"""
    try:
        if not moderator_id or not user_id:
            print("❌ Missing moderator or user ID")
            return
            
        moderator = get_user_by_id(moderator_id)
        user = get_user_by_id(user_id)
        
        if not moderator or not user:
            print(f"❌ Moderator or user not found")
            return
            
        moderator_email = moderator.get('email')
        moderator_name = moderator.get('username', 'Moderator')
        user_name = user.get('username', 'User')
        
        if moderator_email:
            await EmailNotificationService.send_user_comment_to_moderator(
                ticket_id, moderator_email, moderator_name, user_name, comment_text, has_attachment
            )
            
    except Exception as e:
        print(f"❌ Error in notify_user_comment: {str(e)}")
