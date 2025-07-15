from fastapi import APIRouter, Depends, HTTPException, Body, Query
from typing import List, Optional
from bson import ObjectId
from app.schemas.ticket import TicketCreate, TicketOut
from app.core.database import db
from app.services.ticket_service import (
    create_ticket,
    get_tickets,
    assign_ticket,
    update_ticket,
    close_ticket,
    add_comment,
    get_comments,
    notify_user,
    search_tickets,
    get_ticket_stats,
    get_tickets_by_type,
    get_tickets_by_priority,
    get_top_required_skills,
    get_moderator_utilization,
    get_unassigned_tickets,
)
from app.services.user_service import get_user_by_id
from app.services.gemini_service import get_gemini_suggestion
from app.core.security import get_current_active_user, get_current_admin_user
# Import enhanced email notification service
from app.services.email_service_enhanced import EmailNotificationService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("/", response_model=TicketOut)
def create(ticket: TicketCreate, current_user: dict = Depends(get_current_active_user)):
    print(f"[DEBUG] Ticket creation attempt by user: {current_user.get('username', 'unknown')}")
    print(f"[DEBUG] Ticket data: {ticket.dict()}")
    try:
        result = create_ticket(ticket, owner_id=str(current_user["_id"]))
        print(f"[DEBUG] Ticket created successfully: {result}")
        return result
    except Exception as e:
        print(f"[ERROR] Ticket creation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create ticket: {str(e)}")


@router.get("/", response_model=list[TicketOut])
def list_tickets(
    skip: int = 0, limit: int = 10, current_user: dict = Depends(get_current_active_user)
):
    # Regular users can only see their own tickets
    user_id = str(current_user["_id"])
    return get_tickets(skip=skip, limit=limit, owner_id=user_id)


@router.get("/admin/all", response_model=list[TicketOut])
def admin_list_tickets(
    skip: int = 0, limit: int = 100, current_user: dict = Depends(get_current_admin_user)
):
    return get_tickets(skip=skip, limit=limit)


@router.get("/assigned", response_model=list[TicketOut])
def list_assigned_tickets(
    skip: int = 0, limit: int = 20, current_user: dict = Depends(get_current_active_user)
):
    """
    Get tickets assigned to the current user.
    This is useful for moderators to see tickets assigned to them.
    """
    # Check if the user is a moderator
    if not current_user.get("is_moderator") and not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Only moderators and admins can see assigned tickets")
    
    user_id = str(current_user["_id"])
    # Get tickets by assigned_to_id OR where user is in all_assigned_admins list
    query = {
        "$or": [
            {"assigned_to_id": user_id},
            {"all_assigned_admins": user_id}
        ]
    }
    tickets = db["tickets"].find(query).skip(skip).limit(limit)
    return [{**t, "_id": str(t["_id"])} for t in tickets]


@router.get("/unassigned", response_model=list[TicketOut])
def list_unassigned_tickets(
    skip: int = 0, limit: int = 20, current_user: dict = Depends(get_current_active_user)
):
    """
    Get tickets that have not been assigned to anyone yet.
    This is useful for moderators to find tickets that need attention.
    """
    # Check if the user is a moderator or admin
    if not current_user.get("is_moderator") and not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Only moderators and admins can see unassigned tickets")
    
    # Get tickets where assigned_to_id is not set or null
    tickets = db["tickets"].find({
        "$or": [
            {"assigned_to_id": None},
            {"assigned_to_id": {"$exists": False}}
        ]
    }).skip(skip).limit(limit)
    
    return [{**t, "_id": str(t["_id"])} for t in tickets]


@router.post("/{ticket_id}/assign/{user_id}")
async def assign(
    ticket_id: str, user_id: str, current_user: dict = Depends(get_current_admin_user)
):
    if assign_ticket(ticket_id, user_id):
        await notify_user(user_id, f"You have been assigned to ticket {ticket_id}.")
        return {"msg": "Ticket assigned"}
    raise HTTPException(status_code=404, detail="Ticket not found")


@router.put("/{ticket_id}")
async def update(
    ticket_id: str,
    title: str,
    description: str,
    current_user: dict = Depends(get_current_active_user),
):
    if update_ticket(ticket_id, title, description):
        await notify_user(str(current_user["_id"]), f"Your ticket {ticket_id} was updated.")
        return {"msg": "Ticket updated"}
    raise HTTPException(status_code=404, detail="Ticket not found or no changes provided")


# Stats routes - must come before /{ticket_id} route to avoid conflicts
@router.get("/stats")
def get_ticket_stats_endpoint(current_user: dict = Depends(get_current_admin_user)):
    """Get ticket statistics (for admin dashboard)"""
    from app.services.ticket_service import get_ticket_stats as get_stats_service
    return get_stats_service()


@router.get("/stats/by-type")
def get_ticket_stats_by_type(current_user: dict = Depends(get_current_admin_user)):
    """Get tickets grouped by type"""
    return get_tickets_by_type()


@router.get("/stats/by-priority")
def get_ticket_stats_by_priority(current_user: dict = Depends(get_current_admin_user)):
    """Get tickets grouped by priority"""
    return get_tickets_by_priority()


@router.get("/stats/top-skills")
def get_top_skills(current_user: dict = Depends(get_current_admin_user)):
    """Get top skills required by tickets"""
    return get_top_required_skills()


@router.get("/stats/moderator-utilization")
def get_moderator_utilization(current_user: dict = Depends(get_current_admin_user)):
    """Get statistics about moderator workloads"""
    return get_moderator_utilization()


@router.get("/{ticket_id}")
async def get_ticket_detail(
    ticket_id: str, 
    current_user: dict = Depends(get_current_active_user)
):
    """Get detailed information about a specific ticket"""
    from bson import ObjectId
    
    try:
        # Find the ticket
        ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        # Check permissions - users can only see their own tickets unless they're moderators/admins
        is_moderator_or_admin = current_user.get("is_moderator") or current_user.get("is_admin")
        is_owner = ticket.get("owner_id") == str(current_user["_id"])
        is_assigned = ticket.get("assigned_to_id") == str(current_user["_id"])
        
        if not (is_moderator_or_admin or is_owner or is_assigned):
            raise HTTPException(status_code=403, detail="You don't have permission to view this ticket")
        
        # Convert ObjectId to string for JSON serialization
        ticket["_id"] = str(ticket["_id"])
        
        # Add owner info for moderators/admins
        if is_moderator_or_admin:
            try:
                owner = db["users"].find_one({"_id": ObjectId(ticket["owner_id"])})
                if owner:
                    ticket["owner_info"] = {
                        "username": owner.get("username", "Unknown"),
                        "email": owner.get("email", "Unknown")
                    }
            except Exception:
                pass
        
        # Add assigned user info if available
        if ticket.get("assigned_to_id"):
            try:
                assigned_user = db["users"].find_one({"_id": ObjectId(ticket["assigned_to_id"])})
                if assigned_user:
                    ticket["assigned_to"] = {
                        "username": assigned_user.get("username", "Unknown"),
                        "email": assigned_user.get("email", "Unknown")
                    }
            except Exception:
                pass
        
        return ticket
        
    except Exception as e:
        # Handle invalid ObjectId format
        if "ObjectId" in str(e):
            raise HTTPException(status_code=400, detail="Invalid ticket ID format")
        print(f"Error fetching ticket {ticket_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch ticket details")


@router.post("/{ticket_id}/close")
async def close(ticket_id: str, current_user: dict = Depends(get_current_admin_user)):
    if close_ticket(ticket_id):
        from app.core.database import db
        from bson import ObjectId

        # Notify all users assigned/owner (simplified: notify owner)
        t = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        if t and t.get("owner_id"):
            await notify_user(t["owner_id"], f"Your ticket {ticket_id} was closed.")
        return {"msg": "Ticket closed"}
    raise HTTPException(status_code=404, detail="Ticket not found")


@router.patch("/{ticket_id}/status")
async def update_ticket_status(
    ticket_id: str, 
    status: str = Body(..., embed=True),
    current_user: dict = Depends(get_current_active_user)
):
    """
    Update ticket status. Moderators and admins can update any ticket status.
    Regular users can only update their own tickets.
    """
    from app.models.ticket import TicketStatus
    from bson import ObjectId
    from datetime import datetime
    
    # Validate status
    valid_statuses = [s.value for s in TicketStatus]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    # Check permissions
    is_moderator_or_admin = current_user.get("is_moderator") or current_user.get("is_admin")
    
    if not is_moderator_or_admin:
        # Regular users can only update their own tickets
        ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        if ticket.get("owner_id") != str(current_user["_id"]):
            raise HTTPException(status_code=403, detail="You can only update your own tickets")
    
    # Update the status
    result = db["tickets"].update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": {"status": status, "updated_at": datetime.utcnow()}}
    )
    
    if result.modified_count > 0:
        # Send enhanced email notifications for status updates
        if is_moderator_or_admin:
            ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
            if ticket and ticket.get("owner_id") and ticket.get("owner_id") != str(current_user["_id"]):
                # Get user and moderator details for enhanced email
                user = get_user_by_id(ticket["owner_id"]) if ticket.get("owner_id") else None
                moderator = get_user_by_id(str(current_user["_id"]))
                
                if user and user.get('email') and moderator:
                    try:
                        await EmailNotificationService.send_status_update_notification(
                            ticket_id=ticket_id,
                            user_email=user['email'],
                            user_name=user.get('username', 'User'),
                            new_status=status,
                            moderator_name=moderator.get('username', 'Moderator')
                        )
                        print(f"✅ Status update email sent for ticket {ticket_id}")
                    except Exception as e:
                        print(f"❌ Error sending status update email: {str(e)}")
                
                # Also send the basic notification for backward compatibility
                await notify_user(
                    ticket["owner_id"], 
                    f"Your ticket {ticket_id} status was updated to: {status}"
                )
        
        return {"msg": f"Ticket status updated to {status}"}
    
    raise HTTPException(status_code=404, detail="Ticket not found")


@router.post("/{ticket_id}/update-status")
async def update_ticket_status_post(
    ticket_id: str, 
    data: dict = Body(...),
    current_user: dict = Depends(get_current_active_user)
):
    """
    Update ticket status via POST. Moderators and admins can update any ticket status.
    """
    from app.models.ticket import TicketStatus
    from bson import ObjectId
    from datetime import datetime
    
    status = data.get("status")
    if not status:
        raise HTTPException(status_code=400, detail="Status is required")
    
    # Validate status
    valid_statuses = [s.value for s in TicketStatus]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    # Check permissions
    is_moderator_or_admin = current_user.get("is_moderator") or current_user.get("is_admin")
    
    if not is_moderator_or_admin:
        # Regular users can only update their own tickets
        ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        if ticket.get("owner_id") != str(current_user["_id"]):
            raise HTTPException(status_code=403, detail="You can only update your own tickets")
    
    # Update the status
    result = db["tickets"].update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": {"status": status, "updated_at": datetime.utcnow()}}
    )
    
    if result.modified_count > 0:
        # Notify owner if moderator/admin updated the ticket
        if is_moderator_or_admin:
            ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
            if ticket and ticket.get("owner_id") and ticket.get("owner_id") != str(current_user["_id"]):
                await notify_user(
                    ticket["owner_id"], 
                    f"Your ticket {ticket_id} status was updated to: {status}"
                )
        
        return {"msg": f"Ticket status updated to {status}", "new_status": status}
    
    raise HTTPException(status_code=404, detail="Ticket not found")


@router.post("/{ticket_id}/comment")
def comment(
    ticket_id: str, comment: str = Body(...), current_user: dict = Depends(get_current_active_user)
):
    comment_doc = add_comment(ticket_id, str(current_user["_id"]), comment)
    # Convert ObjectId fields to strings for JSON serialization
    if comment_doc:
        if "_id" in comment_doc:
            comment_doc["_id"] = str(comment_doc["_id"])
        if "ticket_id" in comment_doc:
            comment_doc["ticket_id"] = str(comment_doc["ticket_id"])
    return comment_doc



@router.get("/{ticket_id}/comments")
def comments(ticket_id: str, current_user: dict = Depends(get_current_active_user)):
    return get_comments(ticket_id)


@router.get("/search", response_model=list[TicketOut])
def search(
    skip: int = 0,
    limit: int = 10,
    status: Optional[str] = Query(None),
    assignee: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    ticket_type: Optional[str] = Query(None),
    skill: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_active_user)
):
    """
    Search tickets with various filters.
    Regular users will only see their own tickets.
    """
    return search_tickets(
        skip=skip, 
        limit=limit, 
        status=status, 
        assignee=assignee, 
        keyword=keyword,
        priority=priority,
        ticket_type=ticket_type,
        skill=skill,
        current_user=current_user
    )


@router.get("/admin/stats")
def admin_stats(current_user: dict = Depends(get_current_admin_user)):
    return get_ticket_stats()


@router.post("/ai-create", response_model=TicketOut)
async def create_with_ai(ticket: TicketCreate, current_user: dict = Depends(get_current_active_user)):
    """Create a ticket and assign it using AI suggestions."""
    try:
        # Create the ticket
        created_ticket = create_ticket(ticket, owner_id=str(current_user["_id"]))

        # Get AI suggestion for assignment
        ai_suggestion = get_gemini_suggestion(ticket.description)

        # Assign the ticket based on AI suggestion
        assign_ticket(created_ticket["_id"], ai_suggestion)

        # Notify the assigned user (if applicable)
        await notify_user(ai_suggestion, f"You have been assigned a new ticket: {created_ticket['title']}")

        return created_ticket
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create ticket with AI: {str(e)}")


@router.get("/unassigned")
def get_unassigned_tickets(current_user: dict = Depends(get_current_admin_user)):
    """Get all unassigned tickets"""
    return get_unassigned_tickets()


@router.post("/{ticket_id}/assign")
def assign_ticket_to_user(
    ticket_id: str, 
    data: dict = Body(...), 
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Assign a ticket to a specific user (admin/moderator only)
    """
    from app.services.ticket_service import assign_ticket, get_ticket_by_id
    from app.services.user_service import get_user_by_id
    
    # Get the user ID from request body
    user_id = data.get("user_id")
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id is required")
    
    # Verify the user exists and is either admin or moderator
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not (user.get("is_admin") or user.get("is_moderator")):
        raise HTTPException(
            status_code=400, 
            detail="Tickets can only be assigned to admins or moderators"
        )
    
    # Verify ticket exists
    ticket = get_ticket_by_id(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Assign the ticket
    if assign_ticket(ticket_id, user_id):
        # Add notification for the assignee
        from app.services.ticket_service import add_notification
        try:
            add_notification(
                user_id, 
                f"Ticket '{ticket['title']}' has been assigned to you"
            )
            
            # Try to send WebSocket notification
            import asyncio
            from app.routes.ws import send_ws_notification
            try:
                asyncio.create_task(send_ws_notification(
                    user_id, 
                    f"Ticket '{ticket['title']}' has been assigned to you"
                ))
            except:
                pass
        except:
            # Non-critical error, continue
            pass
            
        return {"message": f"Ticket assigned to {user['username']}"}
    
    raise HTTPException(status_code=500, detail="Failed to assign ticket")


@router.post("/{ticket_id}/reassign")
def reassign_ticket(
    ticket_id: str, 
    moderator_id: str = Body(..., embed=True),
    current_user: dict = Depends(get_current_admin_user)
):
    """Admin endpoint to manually reassign tickets to specific moderators"""
    try:
        # Verify the moderator exists and is active
        moderator = db["users"].find_one({
            "_id": ObjectId(moderator_id), 
            "is_moderator": True, 
            "is_active": True
        })
        
        if not moderator:
            raise HTTPException(status_code=404, detail="Moderator not found or inactive")
        
        # Verify the ticket exists
        ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        # Assign the ticket
        success = assign_ticket(ticket_id, moderator_id)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to assign ticket")
        
        # Add admin comment about manual assignment
        add_comment(ticket_id, str(current_user["_id"]), 
                   f"🛡️ MANUAL ASSIGNMENT: I've manually assigned this ticket to {moderator['username']} who has the right expertise to help you. You're in good hands!")
        
        # Clear the manual assignment flag
        db["tickets"].update_one(
            {"_id": ObjectId(ticket_id)},
            {"$unset": {"needs_manual_assignment": "", "admin_notes": ""}}
        )
        
        return {
            "success": True, 
            "message": f"Ticket assigned to {moderator['username']}",
            "assigned_to": {
                "id": moderator_id,
                "username": moderator["username"],
                "email": moderator.get("email", "")
            }
        }
        
    except Exception as e:
        print(f"[ERROR] Reassignment failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to reassign ticket: {str(e)}")


@router.get("/admin/pending-assignment")
def get_tickets_needing_assignment(current_user: dict = Depends(get_current_admin_user)):
    """Get all tickets that need manual assignment by admin"""
    try:
        tickets = list(db["tickets"].find({"needs_manual_assignment": True}))
        
        # Convert ObjectId to string and add owner info
        result = []
        for ticket in tickets:
            ticket["_id"] = str(ticket["_id"])
            
            # Get owner information
            if ticket.get("owner_id"):
                owner = db["users"].find_one({"_id": ObjectId(ticket["owner_id"])})
                if owner:
                    ticket["owner_info"] = {
                        "username": owner.get("username", "Unknown"),
                        "email": owner.get("email", "")
                    }
            
            result.append(ticket)
        
        return result
        
    except Exception as e:
        print(f"[ERROR] Failed to get pending assignments: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get pending assignments: {str(e)}")


@router.get("/{ticket_id}/test-status")
async def test_status_endpoint(ticket_id: str):
    """Test endpoint to verify routing works"""
    return {"message": f"Status endpoint works for ticket {ticket_id}", "ticket_id": ticket_id}
