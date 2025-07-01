from enum import Enum
from datetime import datetime
from typing import List, Optional

class TicketStatus(str, Enum):
    open = "open"
    in_progress = "in_progress"
    closed = "closed"

class TicketPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class TicketType(str, Enum):
    bug = "bug"
    feature = "feature_request"
    question = "question"
    support = "support"
    other = "other"

# MongoDB Ticket model (used for documentation/reference)
class Ticket:
    def __init__(
        self, 
        title: str, 
        description: str, 
        status: TicketStatus = TicketStatus.open, 
        owner_id: Optional[str] = None, 
        assigned_to_id: Optional[str] = None,
        priority: TicketPriority = TicketPriority.medium,
        required_skills: Optional[List[str]] = None,
        ai_notes: Optional[str] = None,
        ticket_type: Optional[str] = None,
        attachments: Optional[List[str]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        closed_at: Optional[datetime] = None
    ):
        self.title = title
        self.description = description
        self.status = status
        self.owner_id = owner_id
        self.assigned_to_id = assigned_to_id
        self.priority = priority
        self.required_skills = required_skills or []
        self.ai_notes = ai_notes
        self.ticket_type = ticket_type
        self.attachments = attachments or []
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.closed_at = closed_at

# MongoDB will use dictionaries, not ORM classes, for storage.
