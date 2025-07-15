from app.core.database import db
from app.models.ticket import TicketStatus, TicketPriority
from app.schemas.ticket import TicketCreate, TicketUpdate
from bson import ObjectId
from app.core.email_utils import send_email
from app.services.user_service import get_user_by_id, get_moderators_with_skills
import asyncio
from app.routes.ws import send_ws_notification
from datetime import datetime
from typing import List, Dict, Any, Optional

# Import enhanced email notification service
from app.services.email_service_enhanced import notify_ticket_created, notify_moderator_response, notify_user_comment

# Event queue for background processing
event_queue = asyncio.Queue()

# Event types
class EventType:
    TICKET_CREATED = "ticket_created"
    TICKET_UPDATED = "ticket_updated"
    TICKET_ASSIGNED = "ticket_assigned"
    TICKET_CLOSED = "ticket_closed"
    COMMENT_ADDED = "comment_added"

async def process_events():
    """Background task to process events from the queue"""
    while True:
        try:
            event = await event_queue.get()
            
            if event["type"] == EventType.TICKET_CREATED:
                await process_ticket_created(event["data"])
            elif event["type"] == EventType.TICKET_ASSIGNED:
                await process_ticket_assigned(event["data"])
            
            event_queue.task_done()
        except Exception as e:
            print(f"Error processing event: {str(e)}")
        
        # Small delay to prevent CPU overuse
        await asyncio.sleep(0.1)

async def add_event(event_type: str, data: Dict[str, Any]):
    """Add an event to the processing queue"""
    await event_queue.put({
        "type": event_type,
        "data": data,
        "timestamp": datetime.utcnow()
    })

def create_ticket(ticket: TicketCreate, owner_id: str):
    """Create a new ticket and trigger AI processing"""
    ticket_dict = {
        "title": ticket.title,
        "description": ticket.description,
        "status": TicketStatus.open.value,
        "priority": TicketPriority.medium.value,
        "owner_id": owner_id,
        "assigned_to_id": None,
        "required_skills": [],
        "ai_notes": None,
        "ticket_type": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    result = db["tickets"].insert_one(ticket_dict)
    ticket_id = str(result.inserted_id)
    ticket_dict["_id"] = ticket_id
    
    # Try to add to event queue for AI processing
    try:
        # Check if we have a running event loop
        loop = asyncio.get_running_loop()
        loop.create_task(add_event(EventType.TICKET_CREATED, {
            "ticket_id": ticket_id,
            "ticket_data": ticket_dict
        }))
    except RuntimeError:
        # No running event loop, process synchronously
        print(f"[DEBUG] No event loop, processing ticket {ticket_id} synchronously")
        try:
            # Process the ticket creation immediately
            asyncio.run(process_ticket_created({
                "ticket_id": ticket_id,
                "ticket_data": ticket_dict
            }))
        except Exception as e:
            print(f"[ERROR] Failed to process ticket creation: {e}")
    
    return ticket_dict

def get_tickets(skip: int = 0, limit: int = 10, owner_id: str = None):
    """
    Get tickets with optional filtering by owner_id.
    If owner_id is provided, only returns tickets created by that user.
    """
    query = {}
    if owner_id:
        query["owner_id"] = owner_id
    
    tickets = db["tickets"].find(query).skip(skip).limit(limit)
    return [{**t, "_id": str(t["_id"])} for t in tickets]

def assign_ticket(ticket_id: str, user_id: str):
    result = db["tickets"].update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": {"assigned_to_id": user_id, "status": TicketStatus.in_progress.value}}
    )
    return result.modified_count > 0

def assign_ticket_to_multiple_admins(ticket_id: str, admin_ids: list):
    """Assign ticket to multiple admins by creating multiple assignment records"""
    # Set the primary assignment to the first admin (for backward compatibility)
    primary_admin = admin_ids[0] if admin_ids else None
    
    if primary_admin:
        # Update the main ticket record
        result = db["tickets"].update_one(
            {"_id": ObjectId(ticket_id)},
            {"$set": {
                "assigned_to_id": primary_admin,
                "status": TicketStatus.in_progress.value,
                "multiple_admin_assignment": True,
                "all_assigned_admins": admin_ids,
                "assignment_type": "multi_admin"
            }}
        )
        return result.modified_count > 0
    return False

def update_ticket(ticket_id: str, title: str = None, description: str = None):
    update_fields = {}
    if title:
        update_fields["title"] = title
    if description:
        update_fields["description"] = description
    if not update_fields:
        return False
    result = db["tickets"].update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": update_fields}
    )
    return result.modified_count > 0

def close_ticket(ticket_id: str):
    result = db["tickets"].update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": {"status": TicketStatus.closed.value}}
    )
    return result.modified_count > 0

def add_comment(ticket_id: str, user_id: str, comment: str):
    from datetime import datetime
    from bson import ObjectId
    comment_doc = {
        "ticket_id": ObjectId(ticket_id),
        "user_id": user_id,
        "comment": comment,
        "timestamp": datetime.utcnow()
    }
    db["comments"].insert_one(comment_doc)
    
    # Send email notifications asynchronously
    try:
        # Get ticket details
        ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        if ticket:
            commenter = get_user_by_id(user_id)
            
            # If moderator commented, notify the user
            if commenter and commenter.get('is_moderator') and ticket.get('owner_id'):
                asyncio.create_task(notify_moderator_response(
                    ticket_id=ticket_id,
                    user_id=ticket['owner_id'],
                    moderator_id=user_id,
                    response_text=comment,
                    is_solution=False
                ))
                
            # If user commented, notify the assigned moderator
            elif ticket.get('assigned_to_id') and user_id == ticket.get('owner_id'):
                asyncio.create_task(notify_user_comment(
                    ticket_id=ticket_id,
                    moderator_id=ticket['assigned_to_id'],
                    user_id=user_id,
                    comment_text=comment,
                    has_attachment=False
                ))
                
    except Exception as e:
        print(f"❌ Error sending comment notification emails: {str(e)}")
    
    return comment_doc

def get_comments(ticket_id: str):
    from bson import ObjectId
    comments = db["comments"].find({"ticket_id": ObjectId(ticket_id)}).sort("timestamp", 1)
    
    # Enhance comments with user information
    enhanced_comments = []
    for c in comments:
        comment_data = {**c, "_id": str(c["_id"]), "ticket_id": str(c["ticket_id"])}
        
        # Get user information
        user = db["users"].find_one({"_id": ObjectId(c["user_id"])})
        if user:
            comment_data["user_info"] = {
                "username": user.get("username", "Unknown"),
                "email": user.get("email", ""),
                "is_moderator": user.get("is_moderator", False),
                "is_admin": user.get("is_admin", False)
            }
        else:
            comment_data["user_info"] = {
                "username": "Unknown User",
                "email": "",
                "is_moderator": False,
                "is_admin": False
            }
        
        enhanced_comments.append(comment_data)
    
    return enhanced_comments

def add_notification(user_id: str, message: str):
    from datetime import datetime
    notification = {
        "user_id": user_id,
        "message": message,
        "timestamp": datetime.utcnow(),
        "read": False
    }
    db["notifications"].insert_one(notification)
    return notification

def get_notifications(user_id: str):
    notes = db["notifications"].find({"user_id": user_id}).sort("timestamp", -1)
    return [{**n, "_id": str(n["_id"])} for n in notes]

def mark_notification_read(notification_id: str):
    from bson import ObjectId
    db["notifications"].update_one({"_id": ObjectId(notification_id)}, {"$set": {"read": True}})

def search_tickets(
    skip=0, 
    limit=10, 
    status=None, 
    assignee=None, 
    keyword=None, 
    priority=None, 
    ticket_type=None, 
    skill=None, 
    current_user=None
):
    """
    Search tickets with various filters.
    If current_user is provided:
    - Regular users can only see their own tickets
    - Moderators can see all tickets or filter by their assigned ones
    - Admins can see all tickets
    """
    from bson import ObjectId
    query = {}
    
    # Apply permission filters based on user role
    if current_user:
        if not current_user.get("is_admin") and not current_user.get("is_moderator"):
            # Regular users can only see their own tickets
            query["owner_id"] = str(current_user["_id"])
    
    # Apply search filters
    if status:
        query["status"] = status
    if assignee:
        query["assigned_to_id"] = assignee
    if priority:
        query["priority"] = priority
    if ticket_type:
        query["ticket_type"] = ticket_type
    if skill:
        # Search for tickets requiring a specific skill
        query["required_skills"] = {"$regex": skill, "$options": "i"}
    if keyword:
        query["$or"] = [
            {"title": {"$regex": keyword, "$options": "i"}},
            {"description": {"$regex": keyword, "$options": "i"}}
        ]
    
    tickets = db["tickets"].find(query).skip(skip).limit(limit)
    return [{**t, "_id": str(t["_id"])} for t in tickets]

def get_ticket_stats():
    from datetime import datetime
    pipeline = [
        {"$group": {
            "_id": "$status",
            "count": {"$sum": 1}
        }}
    ]
    status_counts = list(db["tickets"].aggregate(pipeline))
    
    # Count open tickets (both "open" and "in_progress" are considered open/non-closed)
    open_status_count = next((x["count"] for x in status_counts if x["_id"] == "open"), 0)
    in_progress_count = next((x["count"] for x in status_counts if x["_id"] == "in_progress"), 0)
    total_open_count = open_status_count + in_progress_count
    
    closed_count = next((x["count"] for x in status_counts if x["_id"] == "closed"), 0)
    
    # Average resolution time (for closed tickets)
    closed_tickets = db["tickets"].find({"status": "closed"})
    times = []
    for t in closed_tickets:
        created = t.get("created_at")
        closed = t.get("closed_at")
        if created and closed:
            times.append((closed - created).total_seconds())
    avg_resolution = sum(times) / len(times) / 3600 if times else 0  # in hours
    
    return {
        "open_count": total_open_count,
        "closed_count": closed_count,
        "avg_resolution_hours": round(avg_resolution, 2)
    }

async def notify_user(user_id: str, message: str, subject: str = "AI Ticket System Notification"):
    add_notification(user_id, message)
    user = get_user_by_id(user_id)
    if user and user.get('email'):
        send_email(user['email'], subject, message)
    # Real-time push
    try:
        await send_ws_notification(user_id, message)
    except Exception:
        pass

async def process_ticket_created(data: Dict[str, Any]):
    """Process a newly created ticket with AI analysis"""
    from app.services.gemini_service import analyze_ticket_content
    
    ticket_id = data["ticket_id"]
    ticket_data = data["ticket_data"]
    
    # Use AI to analyze the ticket content
    ai_result = await analyze_ticket_content(ticket_data["title"], ticket_data["description"])
    
    # Update the ticket with AI analysis results
    update_data = {
        "required_skills": ai_result.get("required_skills", []),
        "priority": ai_result.get("priority", TicketPriority.medium.value),
        "ai_notes": ai_result.get("notes"),
        "ticket_type": ai_result.get("ticket_type"),
        "updated_at": datetime.utcnow()
    }
    
    db["tickets"].update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": update_data}
    )
    
    # Try to find a moderator with matching skills
    moderators = get_moderators_with_skills(ai_result.get("required_skills", []))
    
    # Prepare notification data
    assigned_moderator_id = None
    
    # If a suitable moderator is found, assign the ticket
    if moderators and len(moderators) > 0:
        # Choose the first matching moderator (could be enhanced with workload balancing)
        moderator = moderators[0]
        assigned_moderator_id = str(moderator["_id"])
        
        # Assign the ticket
        assign_ticket(ticket_id, assigned_moderator_id)
        
        # Add assignment event
        await add_event(EventType.TICKET_ASSIGNED, {
            "ticket_id": ticket_id,
            "assigned_to": assigned_moderator_id,
            "assigned_to_username": moderator["username"],
            "assignment_type": "skill_match"
        })
        
        # Add a comment explaining the assignment
        add_comment(ticket_id, assigned_moderator_id, 
                   f"🎯 EXPERT ASSIGNED: This ticket has been assigned to me based on my expertise in: {', '.join(ai_result.get('required_skills', []))}")
    else:
        # No matching moderator found - keep unassigned for admin manual assignment
        print(f"[INFO] No moderator found with skills: {ai_result.get('required_skills', [])} - keeping unassigned for admin review")
        
        # Get all active admins for notification purposes
        admins = list(db["users"].find({"is_admin": True, "is_active": True}))
        
        if admins and len(admins) > 0:
            # DO NOT assign to any admin - keep ticket unassigned
            # Just mark it for manual assignment and add a system comment
            
            # Add explanatory comment from system (using first admin as commenter for consistency)
            first_admin = admins[0]
            add_comment(ticket_id, str(first_admin["_id"]), 
                       f"⚠️ ADMIN ATTENTION: This ticket requires expertise in {', '.join(ai_result.get('required_skills', []))} which doesn't match any currently available moderator. The ticket remains unassigned and needs manual assignment by an admin.")
                       
            # Mark ticket for manual moderator assignment but keep it unassigned
            db["tickets"].update_one(
                {"_id": ObjectId(ticket_id)},
                {"$set": {
                    "status": TicketStatus.open.value,  # Keep in open state
                    "assigned_to_id": None,  # Keep unassigned
                    "needs_manual_assignment": True,
                    "required_skills": ai_result.get("required_skills", []),
                    "admin_notes": f"No moderator found with skills: {', '.join(ai_result.get('required_skills', []))} - needs manual assignment",
                    "assignment_type": "awaiting_admin_assignment"
                }}
            )
    
    # Send comprehensive email notifications
    try:
        await notify_ticket_created(
            ticket_id=ticket_id,
            user_id=ticket_data["owner_id"],
            title=ticket_data["title"],
            moderator_id=assigned_moderator_id
        )
        print(f"✅ Email notifications sent for ticket {ticket_id}")
    except Exception as e:
        print(f"❌ Error sending email notifications for ticket {ticket_id}: {str(e)}")

# Continue with the rest of the function for unassigned tickets
async def process_unassigned_ticket_notifications(ticket_id: str, ai_result: Dict[str, Any]):
        # No matching moderator found - keep unassigned for admin manual assignment
        print(f"[INFO] No moderator found with skills: {ai_result.get('required_skills', [])} - keeping unassigned for admin review")
        
        # Get all active admins for notification purposes
        admins = list(db["users"].find({"is_admin": True, "is_active": True}))
        
        if admins and len(admins) > 0:
            # DO NOT assign to any admin - keep ticket unassigned
            # Just mark it for manual assignment and add a system comment
            
            # Add explanatory comment from system (using first admin as commenter for consistency)
            first_admin = admins[0]
            add_comment(ticket_id, str(first_admin["_id"]), 
                       f"� ADMIN ATTENTION: This ticket requires expertise in {', '.join(ai_result.get('required_skills', []))} which doesn't match any currently available moderator. The ticket remains unassigned and needs manual assignment by an admin.")
                       
            # Mark ticket for manual moderator assignment but keep it unassigned
            db["tickets"].update_one(
                {"_id": ObjectId(ticket_id)},
                {"$set": {
                    "status": TicketStatus.open.value,  # Keep in open state
                    "assigned_to_id": None,  # Keep unassigned
                    "needs_manual_assignment": True,
                    "required_skills": ai_result.get("required_skills", []),
                    "admin_notes": f"No moderator found with skills: {', '.join(ai_result.get('required_skills', []))} - needs manual assignment",
                    "assignment_type": "awaiting_admin_assignment"
                }}
            )
            
            # Create notification events for all admins (but don't assign the ticket)
            for admin in admins:
                await add_event(EventType.TICKET_CREATED, {
                    "ticket_id": ticket_id, 
                    "admin_id": str(admin["_id"]),
                    "admin_username": admin["username"],
                    "message": f"New unassigned ticket needs manual assignment: {ai_result.get('title', 'Ticket')}"
                })
                
        else:
            # No admins available - this should rarely happen
            print(f"[ERROR] No admins available for ticket {ticket_id}")
            db["tickets"].update_one(
                {"_id": ObjectId(ticket_id)},
                {"$set": {
                    "status": TicketStatus.open.value,
                    "assigned_to_id": None,
                    "needs_manual_assignment": True,
                    "required_skills": ai_result.get("required_skills", []),
                    "admin_notes": "No moderator found and no admins available",
                    "assignment_type": "awaiting_admin_assignment"
                }}
            )

async def process_ticket_assigned(data: Dict[str, Any]):
    """Process a ticket assignment event"""
    ticket_id = data["ticket_id"]
    assigned_to = data["assigned_to"]
    username = data.get("assigned_to_username", "unknown")
    
    # Get ticket details
    ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
    if not ticket:
        return
    
    # Notify the assignee
    notification_message = f"You have been assigned ticket '{ticket['title']}' (ID: {ticket_id})"
    
    # Add in-app notification
    add_notification(assigned_to, notification_message)
    
    # Send WebSocket notification if user is online
    await send_ws_notification(assigned_to, notification_message)
    
    # Send email notification
    user = get_user_by_id(assigned_to)
    if user and user.get("email"):
        await send_email(
            to_email=user["email"],
            subject=f"New Ticket Assignment: {ticket['title']}",
            body=f"""
            Hello {username},
            
            You have been assigned a new ticket:
            
            Title: {ticket['title']}
            Priority: {ticket.get('priority', 'Medium')}
            
            Description: {ticket['description']}
            
            AI Notes: {ticket.get('ai_notes', 'No AI notes available.')}
            
            Please log in to the system to view and handle this ticket.
            """
        )

def get_tickets_by_type():
    """Get tickets grouped by type"""
    from app.models.ticket import TicketType
    pipeline = [
        {"$group": {
            "_id": "$ticket_type",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}}
    ]
    results = list(db["tickets"].aggregate(pipeline))
    
    # Ensure all ticket types are represented
    all_types = [t.value for t in TicketType]
    result_dict = {r["_id"]: r["count"] for r in results if r["_id"] is not None}
    
    # Add types with zero count if they're not in results
    final_results = []
    for type_value in all_types:
        if type_value in result_dict:
            final_results.append({"type": type_value, "count": result_dict[type_value]})
        else:
            final_results.append({"type": type_value, "count": 0})
            
    return final_results

def get_tickets_by_priority():
    """Get tickets grouped by priority"""
    from app.models.ticket import TicketPriority
    pipeline = [
        {"$group": {
            "_id": "$priority",
            "count": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}}  # Sort by priority low->high
    ]
    results = list(db["tickets"].aggregate(pipeline))
    
    # Ensure all priorities are represented
    all_priorities = [p.value for p in TicketPriority]
    result_dict = {r["_id"]: r["count"] for r in results if r["_id"] is not None}
    
    # Add priorities with zero count if they're not in results
    final_results = []
    for priority in all_priorities:
        if priority in result_dict:
            final_results.append({"priority": priority, "count": result_dict[priority]})
        else:
            final_results.append({"priority": priority, "count": 0})
            
    return final_results

def get_top_required_skills(limit=10):
    """Get top skills required by tickets"""
    # MongoDB aggregation to unwind the skills array and group by skill
    pipeline = [
        {"$match": {"required_skills": {"$exists": True, "$ne": None}}},
        {"$unwind": "$required_skills"},
        {"$group": {
            "_id": "$required_skills",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}},
        {"$limit": limit}
    ]
    
    results = list(db["tickets"].aggregate(pipeline))
    return [{"skill": r["_id"], "count": r["count"]} for r in results]

def get_moderator_utilization():
    """Get statistics about moderator workloads"""
    # Find all moderators
    moderators = list(db["users"].find({"is_moderator": True}, {"_id": 1, "username": 1, "skills": 1}))
    
    # For each moderator, count assigned tickets
    for mod in moderators:
        assigned_count = db["tickets"].count_documents({
            "assigned_to_id": str(mod["_id"]),
            "status": {"$ne": "closed"}
        })
        mod["assigned_tickets"] = assigned_count
        
        # Convert ObjectId to string
        mod["_id"] = str(mod["_id"])
    
    return moderators

def get_unassigned_tickets():
    """Get all unassigned tickets"""
    tickets = db["tickets"].find({
        "$or": [
            {"assigned_to_id": None},
            {"assigned_to_id": {"$exists": False}}
        ],
        "status": "open"
    })
    return [{**t, "_id": str(t["_id"])} for t in tickets]

def get_ticket_by_id(ticket_id: str):
    """Get a ticket by its ID"""
    try:
        ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        if ticket:
            ticket["_id"] = str(ticket["_id"])
        return ticket
    except Exception as e:
        print(f"Error fetching ticket: {str(e)}")
        return None
