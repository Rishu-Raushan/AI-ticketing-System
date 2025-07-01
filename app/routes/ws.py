from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.core.security import get_current_active_user
from typing import Dict

router = APIRouter()

active_connections: Dict[str, WebSocket] = {}

@router.websocket("/ws/notifications/{user_id}")
async def websocket_notifications(websocket: WebSocket, user_id: str):
    await websocket.accept()
    active_connections[user_id] = websocket
    try:
        while True:
            await websocket.receive_text()  # Keep connection alive
    except WebSocketDisconnect:
        del active_connections[user_id]

# Utility to send a notification to a user via websocket
async def send_ws_notification(user_id: str, message: str):
    ws = active_connections.get(user_id)
    if ws:
        await ws.send_text(message)
