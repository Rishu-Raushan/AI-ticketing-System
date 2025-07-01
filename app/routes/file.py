from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from app.core.security import get_current_active_user
from app.core.database import db
from bson import ObjectId
import os

router = APIRouter(prefix="/files", tags=["files"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload/{ticket_id}")
def upload_file(ticket_id: str, file: UploadFile = File(...), current_user: dict = Depends(get_current_active_user)):
    ext = os.path.splitext(file.filename)[1]
    filename = f"{ticket_id}_{ObjectId()}" + ext
    file_path = os.path.join(UPLOAD_DIR, filename)
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    db["attachments"].insert_one({
        "ticket_id": ticket_id,
        "user_id": str(current_user["_id"]),
        "filename": filename,
        "original": file.filename
    })
    return {"filename": filename}

@router.get("/ticket/{ticket_id}")
def list_files(ticket_id: str, current_user: dict = Depends(get_current_active_user)):
    files = db["attachments"].find({"ticket_id": ticket_id})
    return [{"filename": f["filename"], "original": f["original"]} for f in files]

@router.get("/download/{filename}")
def download_file(filename: str, current_user: dict = Depends(get_current_active_user)):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    from fastapi.responses import FileResponse
    return FileResponse(file_path, filename=filename)
