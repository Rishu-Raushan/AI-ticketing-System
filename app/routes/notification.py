from fastapi import APIRouter, Depends
from app.core.security import get_current_active_user
from app.services.ticket_service import get_notifications, mark_notification_read

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.get("/")
def list_notifications(current_user: dict = Depends(get_current_active_user)):
    return get_notifications(str(current_user["_id"]))

@router.post("/read/{notification_id}")
def read_notification(notification_id: str, current_user: dict = Depends(get_current_active_user)):
    mark_notification_read(notification_id)
    return {"msg": "Notification marked as read"}
