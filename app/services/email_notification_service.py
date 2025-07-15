"""
Enhanced Email Notification Service for AI Ticket System

This module provides comprehensive email notifications for all ticket-related activities:
1. Ticket creation notifications
2. Assignment notifications  
3. Comment/solution notifications
4. Attachment notifications
5. Status update notifications
"""

import os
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
            admins = list(get_all_users())
            return [user for user in admins if user.get('is_admin', False)]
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
                <p>Please do not reply to this email. Log in to the system to take action.</p>
                <p style="margin-top: 10px;">
                    <a href="http://localhost:3000" style="color: #1976d2; text-decoration: none;">🌐 Access Dashboard</a>
                </p>
            </div>
            </div>
        </div>
        """
    
    @staticmethod
    async def send_ticket_creation_notifications(ticket_id: str, user_id: str, assigned_moderator_id: Optional[str] = None):
        """
        Send notifications when a new ticket is created
        
        Args:
            ticket_id: ID of the created ticket
            user_id: ID of the user who created the ticket
            assigned_moderator_id: ID of assigned moderator (if any)
        """
        try:
            # Get ticket details
            ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
            if not ticket:
                return
            
            user = get_user_by_id(user_id)
            if not user:
                return
            
            # 1. Send confirmation email to user
            await EmailNotificationService._send_user_ticket_created_email(ticket, user, assigned_moderator_id)
            
            # 2. Send notification to assigned moderator (if any)
            if assigned_moderator_id:
                await EmailNotificationService._send_moderator_assignment_email(ticket, user, assigned_moderator_id)
            
            # 3. Send notification to all admins
            await EmailNotificationService._send_admin_ticket_created_email(ticket, user, assigned_moderator_id)
            
        except Exception as e:
            print(f"Error sending ticket creation notifications: {str(e)}")
    
    @staticmethod
    async def _send_user_ticket_created_email(ticket: Dict, user: Dict, assigned_moderator_id: Optional[str]):
        """Send ticket creation confirmation to user"""
        moderator_info = ""
        if assigned_moderator_id:
            moderator = get_user_by_id(assigned_moderator_id)
            if moderator:
                moderator_info = f"""
                <div style="background-color: #e8f5e8; padding: 15px; border-radius: 5px; margin: 15px 0;">
                    <h3 style="color: #2e7d32; margin: 0 0 10px 0;">✅ Ticket Assigned</h3>
                    <p style="margin: 0; color: #2e7d32;">Your ticket has been assigned to <strong>{moderator.get('username', 'N/A')}</strong></p>
                    <p style="margin: 5px 0 0 0; color: #2e7d32; font-size: 14px;">You can expect a response soon!</p>
                </div>
                """
        else:
            moderator_info = """
            <div style="background-color: #fff3e0; padding: 15px; border-radius: 5px; margin: 15px 0;">
                <h3 style="color: #f57c00; margin: 0 0 10px 0;">⏳ Assignment in Progress</h3>
                <p style="margin: 0; color: #f57c00;">Your ticket is being reviewed for assignment to the best moderator.</p>
            </div>
            """
        
        priority_color = {
            'low': '#4caf50',
            'medium': '#ff9800', 
            'high': '#f44336',
            'critical': '#d32f2f'
        }.get(ticket.get('priority', 'medium').lower(), '#ff9800')
        
        html_body = f"""
        {EmailNotificationService._get_email_template_header()}
        
        <h2 style="color: #1976d2; margin: 0 0 20px 0;">🎫 Ticket Created Successfully!</h2>
        
        <p style="font-size: 16px; color: #333;">Hello <strong>{user.get('username', 'N/A')}</strong>,</p>
        
        <p>Your support ticket has been created successfully in our AI Ticket System.</p>
        
        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin: 0 0 15px 0; color: #333;">📋 Ticket Details</h3>
            <p><strong>Ticket ID:</strong> {ticket.get('_id')}</p>
            <p><strong>Title:</strong> {ticket.get('title', 'N/A')}</p>
            <p><strong>Priority:</strong> <span style="color: {priority_color}; font-weight: bold;">{ticket.get('priority', 'Medium').upper()}</span></p>
            <p><strong>Status:</strong> {ticket.get('status', 'Open').title()}</p>
            <p><strong>Created:</strong> {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC</p>
        </div>
        
        {moderator_info}
        
        <div style="background-color: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <h3 style="color: #1976d2; margin: 0 0 10px 0;">🤖 AI Analysis</h3>
            <p style="margin: 0; color: #1976d2;">{ticket.get('ai_notes', 'AI analysis is being processed...')}</p>
        </div>
        
        <p style="margin: 20px 0;"><strong>What's Next?</strong></p>
        <ul style="color: #555;">
            <li>Our system will automatically assign the best moderator for your issue</li>
            <li>You'll receive email updates when moderators respond</li>
            <li>You can track progress and add comments in your dashboard</li>
        </ul>
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="http://localhost:3000/ticket/{ticket.get('_id')}" 
               style="background-color: #1976d2; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold;">
               📱 View Ticket Details
            </a>
        </div>
        
        {EmailNotificationService._get_email_template_footer()}
        """
        
        if user.get('email'):
            await send_email(
                to_email=user['email'],
                subject=f"✅ Ticket Created: {ticket.get('title', 'N/A')} (#{ticket.get('_id')})",
                body=html_body
            )
    
    @staticmethod
    async def _send_moderator_assignment_email(ticket: Dict, user: Dict, moderator_id: str):
        """Send assignment notification to moderator"""
        moderator = get_user_by_id(moderator_id)
        if not moderator or not moderator.get('email'):
            return
        
        priority_color = {
            'low': '#4caf50',
            'medium': '#ff9800', 
            'high': '#f44336',
            'critical': '#d32f2f'
        }.get(ticket.get('priority', 'medium').lower(), '#ff9800')
        
        html_body = f"""
        {EmailNotificationService._get_email_template_header()}
        
        <h2 style="color: #1976d2; margin: 0 0 20px 0;">🎯 New Ticket Assigned to You!</h2>
        
        <p style="font-size: 16px; color: #333;">Hello <strong>{moderator.get('username', 'N/A')}</strong>,</p>
        
        <p>A new ticket has been assigned to you for resolution.</p>
        
        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin: 0 0 15px 0; color: #333;">📋 Ticket Details</h3>
            <p><strong>Ticket ID:</strong> {ticket.get('_id')}</p>
            <p><strong>Title:</strong> {ticket.get('title', 'N/A')}</p>
            <p><strong>Priority:</strong> <span style="color: {priority_color}; font-weight: bold;">{ticket.get('priority', 'Medium').upper()}</span></p>
            <p><strong>Created by:</strong> {user.get('username', 'N/A')} ({user.get('email', 'N/A')})</p>
            <p><strong>Description:</strong></p>
            <div style="background-color: white; padding: 10px; border-left: 3px solid #1976d2; margin: 10px 0;">
                {ticket.get('description', 'No description provided')}
            </div>
        </div>
        
        <div style="background-color: #e8f5e8; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <h3 style="color: #2e7d32; margin: 0 0 10px 0;">🤖 AI Analysis & Recommendations</h3>
            <p style="margin: 0; color: #2e7d32;">{ticket.get('ai_notes', 'AI analysis is being processed...')}</p>
            {f"<p style='margin: 10px 0 0 0; color: #2e7d32;'><strong>Required Skills:</strong> {', '.join(ticket.get('required_skills', []))}</p>" if ticket.get('required_skills') else ""}
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="http://localhost:3000/ticket/{ticket.get('_id')}" 
               style="background-color: #2e7d32; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold; margin-right: 10px;">
               🔧 Handle Ticket
            </a>
            <a href="http://localhost:3000/dashboard" 
               style="background-color: #1976d2; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold;">
               📊 View Dashboard
            </a>
        </div>
        
        {EmailNotificationService._get_email_template_footer()}
        """
        
        await send_email(
            to_email=moderator['email'],
            subject=f"🎯 New Ticket Assignment: {ticket.get('title', 'N/A')} (#{ticket.get('_id')})",
            body=html_body
        )
    
    @staticmethod
    async def _send_admin_ticket_created_email(ticket: Dict, user: Dict, assigned_moderator_id: Optional[str]):
        """Send ticket creation notification to all admins"""
        admins = EmailNotificationService._get_all_admins()
        
        moderator_info = ""
        if assigned_moderator_id:
            moderator = get_user_by_id(assigned_moderator_id)
            if moderator:
                moderator_info = f"""
                <div style="background-color: #e8f5e8; padding: 15px; border-radius: 5px; margin: 15px 0;">
                    <h3 style="color: #2e7d32; margin: 0 0 10px 0;">✅ Auto-Assigned</h3>
                    <p style="margin: 0; color: #2e7d32;">Assigned to: <strong>{moderator.get('username', 'N/A')}</strong> ({moderator.get('email', 'N/A')})</p>
                </div>
                """
        else:
            moderator_info = """
            <div style="background-color: #fff3e0; padding: 15px; border-radius: 5px; margin: 15px 0;">
                <h3 style="color: #f57c00; margin: 0 0 10px 0;">⚠️ Manual Assignment Required</h3>
                <p style="margin: 0; color: #f57c00;"><strong>No suitable moderator found.</strong> Please assign manually.</p>
            </div>
            """
        
        priority_color = {
            'low': '#4caf50',
            'medium': '#ff9800', 
            'high': '#f44336',
            'critical': '#d32f2f'
        }.get(ticket.get('priority', 'medium').lower(), '#ff9800')
        
        html_body = f"""
        {EmailNotificationService._get_email_template_header()}
        
        <h2 style="color: #1976d2; margin: 0 0 20px 0;">📋 New Ticket Created</h2>
        
        <p style="font-size: 16px; color: #333;">Admin Notification,</p>
        
        <p>A new support ticket has been created in the system.</p>
        
        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin: 0 0 15px 0; color: #333;">📋 Ticket Information</h3>
            <p><strong>Ticket ID:</strong> {ticket.get('_id')}</p>
            <p><strong>Title:</strong> {ticket.get('title', 'N/A')}</p>
            <p><strong>Priority:</strong> <span style="color: {priority_color}; font-weight: bold;">{ticket.get('priority', 'Medium').upper()}</span></p>
            <p><strong>Created by:</strong> {user.get('username', 'N/A')} ({user.get('email', 'N/A')})</p>
            <p><strong>Required Skills:</strong> {', '.join(ticket.get('required_skills', [])) if ticket.get('required_skills') else 'None specified'}</p>
        </div>
        
        {moderator_info}
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="http://localhost:3000/admin" 
               style="background-color: #f44336; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold; margin-right: 10px;">
               🛠️ Admin Dashboard
            </a>
            <a href="http://localhost:3000/ticket/{ticket.get('_id')}" 
               style="background-color: #1976d2; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold;">
               👁️ View Ticket
            </a>
        </div>
        
        {EmailNotificationService._get_email_template_footer()}
        """
        
        for admin in admins:
            if admin.get('email'):
                await send_email(
                    to_email=admin['email'],
                    subject=f"📋 New Ticket: {ticket.get('title', 'N/A')} - Assignment {'Complete' if assigned_moderator_id else 'Required'}",
                    body=html_body
                )
    
    @staticmethod
    async def send_comment_notification(ticket_id: str, commenter_id: str, comment_text: str, is_solution: bool = False):
        """
        Send notifications when a comment/solution is added
        
        Args:
            ticket_id: ID of the ticket
            commenter_id: ID of the person who added the comment
            comment_text: The comment content
            is_solution: Whether this is an expert solution
        """
        try:
            ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
            if not ticket:
                return
            
            commenter = get_user_by_id(commenter_id)
            if not commenter:
                return
            
            # Determine recipients based on commenter role
            if commenter.get('is_moderator') or commenter.get('is_admin'):
                # Moderator/Admin commented - notify user
                if ticket.get('owner_id'):
                    await EmailNotificationService._send_user_comment_notification(ticket, commenter, comment_text, is_solution)
            else:
                # User commented - notify assigned moderator and admins
                if ticket.get('assigned_to_id'):
                    await EmailNotificationService._send_moderator_comment_notification(ticket, commenter, comment_text)
                
                # Also notify admins about user comments
                await EmailNotificationService._send_admin_comment_notification(ticket, commenter, comment_text)
                
        except Exception as e:
            print(f"Error sending comment notifications: {str(e)}")
    
    @staticmethod
    async def _send_user_comment_notification(ticket: Dict, commenter: Dict, comment_text: str, is_solution: bool):
        """Send comment notification to ticket owner"""
        owner_id = ticket.get('owner_id')
        if not owner_id:
            return
        user = get_user_by_id(str(owner_id))
        if not user or not user.get('email'):
            return
        
        comment_type = "💡 Expert Solution" if is_solution else "💬 New Comment"
        bg_color = "#e8f5e8" if is_solution else "#e3f2fd"
        text_color = "#2e7d32" if is_solution else "#1976d2"
        
        html_body = f"""
        {EmailNotificationService._get_email_template_header()}
        
        <h2 style="color: #1976d2; margin: 0 0 20px 0;">{comment_type} on Your Ticket</h2>
        
        <p style="font-size: 16px; color: #333;">Hello <strong>{user.get('username', 'N/A')}</strong>,</p>
        
        <p>{'A solution has been provided' if is_solution else 'A new comment has been added'} to your ticket by <strong>{commenter.get('username', 'N/A')}</strong>.</p>
        
        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin: 0 0 15px 0; color: #333;">📋 Ticket: {ticket.get('title', 'N/A')}</h3>
            <p><strong>Ticket ID:</strong> {ticket.get('_id')}</p>
            <p><strong>Status:</strong> {ticket.get('status', 'Open').title()}</p>
        </div>
        
        <div style="background-color: {bg_color}; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="color: {text_color}; margin: 0 0 15px 0;">{comment_type}</h3>
            <p style="margin: 0 0 10px 0; color: #333;"><strong>From:</strong> {commenter.get('username', 'N/A')} ({'Moderator' if commenter.get('is_moderator') else 'Admin' if commenter.get('is_admin') else 'User'})</p>
            <div style="background-color: white; padding: 15px; border-left: 3px solid {text_color}; border-radius: 3px;">
                {comment_text}
            </div>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="http://localhost:3000/ticket/{ticket.get('_id')}" 
               style="background-color: #1976d2; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold;">
               📱 View Full Conversation
            </a>
        </div>
        
        {EmailNotificationService._get_email_template_footer()}
        """
        
        await send_email(
            to_email=user['email'],
            subject=f"{comment_type}: {ticket.get('title', 'N/A')} (#{ticket.get('_id')})",
            body=html_body
        )
    
    @staticmethod
    async def _send_moderator_comment_notification(ticket: Dict, commenter: Dict, comment_text: str):
        """Send user comment notification to assigned moderator"""
        assigned_to_id = ticket.get('assigned_to_id')
        if not assigned_to_id:
            return
        moderator = get_user_by_id(str(assigned_to_id))
        if not moderator or not moderator.get('email'):
            return
        
        html_body = f"""
        {EmailNotificationService._get_email_template_header()}
        
        <h2 style="color: #1976d2; margin: 0 0 20px 0;">💬 User Update on Assigned Ticket</h2>
        
        <p style="font-size: 16px; color: #333;">Hello <strong>{moderator.get('username', 'N/A')}</strong>,</p>
        
        <p>The user <strong>{commenter.get('username', 'N/A')}</strong> has added a comment to their ticket that you're handling.</p>
        
        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin: 0 0 15px 0; color: #333;">📋 Ticket: {ticket.get('title', 'N/A')}</h3>
            <p><strong>Ticket ID:</strong> {ticket.get('_id')}</p>
            <p><strong>Status:</strong> {ticket.get('status', 'Open').title()}</p>
            <p><strong>Priority:</strong> {ticket.get('priority', 'Medium').title()}</p>
        </div>
        
        <div style="background-color: #fff3e0; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="color: #f57c00; margin: 0 0 15px 0;">💬 User Comment</h3>
            <p style="margin: 0 0 10px 0; color: #333;"><strong>From:</strong> {commenter.get('username', 'N/A')} ({commenter.get('email', 'N/A')})</p>
            <div style="background-color: white; padding: 15px; border-left: 3px solid #f57c00; border-radius: 3px;">
                {comment_text}
            </div>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="http://localhost:3000/ticket/{ticket.get('_id')}" 
               style="background-color: #2e7d32; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold;">
               🔧 Respond to User
            </a>
        </div>
        
        {EmailNotificationService._get_email_template_footer()}
        """
        
        await send_email(
            to_email=moderator['email'],
            subject=f"💬 User Update: {ticket.get('title', 'N/A')} (#{ticket.get('_id')})",
            body=html_body
        )
    
    @staticmethod
    async def _send_admin_comment_notification(ticket: Dict, commenter: Dict, comment_text: str):
        """Send user comment notification to admins"""
        admins = EmailNotificationService._get_all_admins()
        
        html_body = f"""
        {EmailNotificationService._get_email_template_header()}
        
        <h2 style="color: #1976d2; margin: 0 0 20px 0;">💬 User Activity Update</h2>
        
        <p style="font-size: 16px; color: #333;">Admin Notification,</p>
        
        <p>User <strong>{commenter.get('username', 'N/A')}</strong> has added a comment to ticket <strong>{ticket.get('title', 'N/A')}</strong>.</p>
        
        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin: 0 0 15px 0; color: #333;">📋 Ticket Information</h3>
            <p><strong>Ticket ID:</strong> {ticket.get('_id')}</p>
            <p><strong>Title:</strong> {ticket.get('title', 'N/A')}</p>
            assigned_to = 'Unassigned'
            assigned_to_id = ticket.get('assigned_to_id')
            if assigned_to_id:
                assigned_user = get_user_by_id(str(assigned_to_id))
                if assigned_user:
                    assigned_to = assigned_user.get('username', 'Unassigned')
            
            html_content = f"""
            {EmailNotificationService._get_email_template_header()}
            
            <h2 style="color: #1976d2; margin-bottom: 20px;">📋 New Ticket Created</h2>
            
            <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #333;">Ticket Details</h3>
                <p><strong>Ticket ID:</strong> {ticket_id}</p>
                <p><strong>Title:</strong> {title}</p>
                <p><strong>Created by:</strong> {user_username} ({user_email})</p>
                <p><strong>Priority:</strong> <span style="color: {priority_color}; font-weight: bold;">{priority}</span></p>
                <p><strong>Status:</strong> <span style="color: #2196f3; font-weight: bold;">{status}</span></p>
                <p><strong>Assigned to:</strong> {assigned_to}</p>
            </div>
        
        <div style="background-color: #e3f2fd; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="color: #1976d2; margin: 0 0 15px 0;">💬 User Comment</h3>
            <div style="background-color: white; padding: 15px; border-left: 3px solid #1976d2; border-radius: 3px;">
                {comment_text}
            </div>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="http://localhost:3000/admin" 
               style="background-color: #f44336; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold;">
               🛠️ Admin Dashboard
            </a>
        </div>
        
        {EmailNotificationService._get_email_template_footer()}
        """
        
        for admin in admins:
            if admin.get('email'):
                await send_email(
                    to_email=admin['email'],
                    subject=f"💬 User Activity: {ticket.get('title', 'N/A')} (#{ticket.get('_id')})",
                    body=html_body
                )
    
    @staticmethod
    async def send_attachment_notification(ticket_id: str, uploader_id: str, filename: str):
        """
        Send notifications when an attachment is uploaded
        
        Args:
            ticket_id: ID of the ticket
            uploader_id: ID of the person who uploaded the file
            filename: Name of the uploaded file
        """
        try:
            ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
            if not ticket:
                return
            
            uploader = get_user_by_id(uploader_id)
            if not uploader:
                return
            
            # Determine recipients based on uploader role
            if uploader.get('is_moderator') or uploader.get('is_admin'):
                # Moderator/Admin uploaded - notify user
                if ticket.get('owner_id'):
                    await EmailNotificationService._send_user_attachment_notification(ticket, uploader, filename)
            else:
                # User uploaded - notify assigned moderator
                if ticket.get('assigned_to_id'):
                    await EmailNotificationService._send_moderator_attachment_notification(ticket, uploader, filename)
                
        except Exception as e:
            print(f"Error sending attachment notifications: {str(e)}")
    
    @staticmethod
    async def _send_user_attachment_notification(ticket: Dict, uploader: Dict, filename: str):
        """Send attachment notification to ticket owner"""
        user = get_user_by_id(ticket.get('owner_id'))
        if not user or not user.get('email'):
            return
        
        html_body = f"""
        {EmailNotificationService._get_email_template_header()}
        
        <h2 style="color: #1976d2; margin: 0 0 20px 0;">📎 New Attachment on Your Ticket</h2>
        
        <p style="font-size: 16px; color: #333;">Hello <strong>{user.get('username', 'N/A')}</strong>,</p>
        
        <p>An attachment has been added to your ticket by <strong>{uploader.get('username', 'N/A')}</strong>.</p>
        
        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin: 0 0 15px 0; color: #333;">📋 Ticket: {ticket.get('title', 'N/A')}</h3>
            <p><strong>Ticket ID:</strong> {ticket.get('_id')}</p>
        </div>
        
        <div style="background-color: #e8f5e8; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="color: #2e7d32; margin: 0 0 15px 0;">📎 New Attachment</h3>
            <p style="margin: 0; color: #333;"><strong>File:</strong> {filename}</p>
            <p style="margin: 5px 0 0 0; color: #333;"><strong>Uploaded by:</strong> {uploader.get('username', 'N/A')} ({'Moderator' if uploader.get('is_moderator') else 'Admin'})</p>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="http://localhost:3000/ticket/{ticket.get('_id')}" 
               style="background-color: #1976d2; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold;">
               📱 View Attachment
            </a>
        </div>
        
        {EmailNotificationService._get_email_template_footer()}
        """
        
        await send_email(
            to_email=user['email'],
            subject=f"📎 New Attachment: {ticket.get('title', 'N/A')} (#{ticket.get('_id')})",
            body=html_body
        )
    
    @staticmethod
    async def _send_moderator_attachment_notification(ticket: Dict, uploader: Dict, filename: str):
        """Send user attachment notification to assigned moderator"""
        moderator = get_user_by_id(ticket.get('assigned_to_id'))
        if not moderator or not moderator.get('email'):
            return
        
        html_body = f"""
        {EmailNotificationService._get_email_template_header()}
        
        <h2 style="color: #1976d2; margin: 0 0 20px 0;">📎 User Added Attachment</h2>
        
        <p style="font-size: 16px; color: #333;">Hello <strong>{moderator.get('username', 'N/A')}</strong>,</p>
        
        <p>The user <strong>{uploader.get('username', 'N/A')}</strong> has uploaded an attachment to their ticket.</p>
        
        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin: 0 0 15px 0; color: #333;">📋 Ticket: {ticket.get('title', 'N/A')}</h3>
            <p><strong>Ticket ID:</strong> {ticket.get('_id')}</p>
        </div>
        
        <div style="background-color: #fff3e0; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="color: #f57c00; margin: 0 0 15px 0;">📎 New Attachment</h3>
            <p style="margin: 0; color: #333;"><strong>File:</strong> {filename}</p>
            <p style="margin: 5px 0 0 0; color: #333;"><strong>Uploaded by:</strong> {uploader.get('username', 'N/A')} ({uploader.get('email', 'N/A')})</p>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <a href="http://localhost:3000/ticket/{ticket.get('_id')}" 
               style="background-color: #2e7d32; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold;">
               📎 View Attachment
            </a>
        </div>
        
        {EmailNotificationService._get_email_template_footer()}
        """
        
        await send_email(
            to_email=moderator['email'],
            subject=f"📎 User Attachment: {ticket.get('title', 'N/A')} (#{ticket.get('_id')})",
            body=html_body
        )
