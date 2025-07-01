from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.core.security import verify_password, create_access_token
from app.services.user_service import get_user_by_username
from datetime import timedelta

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    print(f"[DEBUG] Login attempt for username: {form_data.username}")
    user = get_user_by_username(form_data.username)
    print(f"[DEBUG] User lookup result: {user}")
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        print(f"[ERROR] Invalid credentials for username: {form_data.username}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    access_token = create_access_token(
        data={"sub": user["username"]},
        expires_delta=timedelta(minutes=30)
    )
    print(f"[DEBUG] Login successful for username: {form_data.username}")
    return {"access_token": access_token, "token_type": "bearer"}
