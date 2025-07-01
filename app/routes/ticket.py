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
from app.services.gemini_service import get_gemini_suggestion
from app.core.security import get_current_active_user, get_current_admin_user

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
    # Get tickets by assigned_to_id
    tickets = db["tickets"].find({"assigned_to_id": user_id}).skip(skip).limit(limit)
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


@router.post("/{ticket_id}/comment")
def comment(
    ticket_id: str, comment: str = Body(...), current_user: dict = Depends(get_current_active_user)
):
    return add_comment(ticket_id, str(current_user["_id"]), comment)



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


@router.get("/stats")
def get_ticket_stats(current_user: dict = Depends(get_current_admin_user)):
    """Get ticket statistics (for admin dashboard)"""
    return get_ticket_stats()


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


# Get single ticket by ID - This MUST come AFTER all specific routes to avoid conflicts
@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: str, current_user: dict = Depends(get_current_active_user)):
    """
    Get a single ticket by ID. 
    Users can only access their own tickets unless they are admin/moderator.
    """
    try:
        # Try to find the ticket by ObjectId
        ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        # Check permissions: users can only see their own tickets
        if (not current_user.get("is_admin") and 
            not current_user.get("is_moderator") and 
            str(ticket["owner_id"]) != str(current_user["_id"])):
            raise HTTPException(status_code=403, detail="Not authorized to view this ticket")
        
        # Convert ObjectId to string for JSON serialization
        ticket["_id"] = str(ticket["_id"])
        
        return ticket
        
    except Exception as e:
        if "not a valid ObjectId" in str(e):
            raise HTTPException(status_code=400, detail="Invalid ticket ID format")
        raise HTTPException(status_code=500, detail=f"Failed to fetch ticket: {str(e)}")
