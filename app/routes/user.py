from fastapi import APIRouter, HTTPException, status, Depends, Body
from app.schemas.user import UserCreate, UserOut, ModeratorCreate, UserSkillsUpdate
from app.services.user_service import (
    create_user,
    get_user_by_username,
    get_user_by_email,
    get_all_users,
    set_user_active,
    set_user_admin,
    set_user_moderator,
    update_user_skills,
    get_all_moderators,
)
from app.core.security import get_current_admin_user, get_current_active_user

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/register", response_model=UserOut)
def register(user: UserCreate):
    try:
        print(f"[DEBUG] Registration attempt for user: {user.username}, email: {user.email}")
        print(f"[DEBUG] Registration data: {user.dict()}")
        
        # Check if user already exists by username
        print("[DEBUG] Checking if username already exists...")
        db_user = get_user_by_username(user.username)
        print(f"[DEBUG] Username check result: {db_user}")
        
        if db_user:
            print("[DEBUG] Username already exists, raising 400 error")
            raise HTTPException(status_code=400, detail="Username already registered")
        
        # Check if email already exists
        print("[DEBUG] Checking if email already exists...")
        db_user_email = get_user_by_email(user.email)
        print(f"[DEBUG] Email check result: {db_user_email}")
        
        if db_user_email:
            print("[DEBUG] Email already exists, raising 400 error")
            raise HTTPException(status_code=400, detail="Email already registered")
        # For now, create user
        print("[DEBUG] Creating new user...")
        created_user = create_user(user)
        print(f"[DEBUG] User created successfully: {created_user}")
        return created_user
    except HTTPException as e:
        print(f"[ERROR] HTTPException in registration: {e.detail}")
        raise
    except Exception as e:
        print(f"[ERROR] Unexpected error in registration: {str(e)}")
        print(f"[ERROR] Exception type: {type(e)}")
        import traceback
        print(f"[ERROR] Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")


@router.get("/admin/list")
def admin_list_users(current_user: dict = Depends(get_current_admin_user)):
    try:
        users = get_all_users()
        # Convert ObjectId to string for proper serialization
        for user in users:
            if "_id" in user and not isinstance(user["_id"], str):
                user["_id"] = str(user["_id"])
        return users
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch users: {str(e)}")


@router.post("/admin/{user_id}/activate")
def admin_activate_user(user_id: str, current_user: dict = Depends(get_current_admin_user)):
    if set_user_active(user_id, True):
        return {"msg": "User activated"}
    raise HTTPException(status_code=404, detail="User not found")


@router.post("/admin/{user_id}/deactivate")
def admin_deactivate_user(user_id: str, current_user: dict = Depends(get_current_admin_user)):
    if set_user_active(user_id, False):
        return {"msg": "User deactivated"}
    raise HTTPException(status_code=404, detail="User not found")


@router.post("/admin/{user_id}/promote")
def admin_promote_user(user_id: str, current_user: dict = Depends(get_current_admin_user)):
    if set_user_admin(user_id, True):
        return {"msg": "User promoted to admin"}
    raise HTTPException(status_code=404, detail="User not found")


@router.post("/admin/{user_id}/demote")
def admin_demote_user(user_id: str, current_user: dict = Depends(get_current_admin_user)):
    if set_user_admin(user_id, False):
        return {"msg": "User demoted from admin"}
    raise HTTPException(status_code=404, detail="User not found")


@router.get("/")
def list_users(current_user: dict = Depends(get_current_admin_user)):
    try:
        users = get_all_users()
        # Convert ObjectId to string for proper serialization
        for user in users:
            if "_id" in user and not isinstance(user["_id"], str):
                user["_id"] = str(user["_id"])
        return users
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch users: {str(e)}")


@router.post("/admin/create", response_model=UserOut)
def create_admin(user: UserCreate, current_admin: dict = Depends(get_current_admin_user)):
    """Endpoint to create a new admin user, restricted to existing admins."""
    if not current_admin.get("is_admin"):
        raise HTTPException(status_code=403, detail="Only admins can create other admins.")

    # Check if username or email already exists
    if get_user_by_username(user.username) or get_user_by_email(user.email):
        raise HTTPException(status_code=400, detail="User with this username or email already exists.")

    # Create the admin user
    new_admin = create_user(user)
    set_user_admin(new_admin["_id"], is_admin=True)
    return new_admin


@router.post("/moderator/create", response_model=UserOut)
def create_moderator(user: ModeratorCreate, current_admin: dict = Depends(get_current_admin_user)):
    """Endpoint to create a new moderator, restricted to admins."""
    if not current_admin.get("is_admin"):
        raise HTTPException(status_code=403, detail="Only admins can create moderators.")

    # Check if user already exists
    if get_user_by_username(user.username) or get_user_by_email(user.email):
        raise HTTPException(status_code=400, detail="User with this username or email already exists.")

    # Create the moderator user
    new_moderator = create_user(user)
    set_user_moderator(new_moderator["_id"], True)
    return new_moderator


@router.post("/admin/{user_id}/make-moderator")
def make_moderator(user_id: str, skills_data: UserSkillsUpdate = Body(default=None), current_user: dict = Depends(get_current_admin_user)):
    """Set a user as moderator, restricted to admins."""
    skills = skills_data.skills if skills_data else []
    if set_user_moderator(user_id, True, skills):
        return {"msg": "User set as moderator", "skills": skills}
    raise HTTPException(status_code=404, detail="User not found")


@router.post("/admin/{user_id}/remove-moderator")
def remove_moderator(user_id: str, current_user: dict = Depends(get_current_admin_user)):
    """Remove moderator role from a user, restricted to admins."""
    if set_user_moderator(user_id, False, []):
        return {"msg": "User removed from moderator role"}
    raise HTTPException(status_code=404, detail="User not found")


@router.get("/me")
async def get_current_user_info(current_user: dict = Depends(get_current_active_user)):
    """
    Get detailed information about the currently authenticated user.
    This endpoint is essential for frontend to know user roles and permissions.
    """
    # Convert ObjectId to string for proper serialization
    if "_id" in current_user and not isinstance(current_user["_id"], str):
        current_user["_id"] = str(current_user["_id"])
    
    return current_user


@router.post("/admin/{user_id}/update-skills")
def update_user_skills_endpoint(
    user_id: str, 
    skills_data: UserSkillsUpdate = Body(...), 
    current_user: dict = Depends(get_current_admin_user)
):
    """Update skills for a user (can be regular user, moderator, or admin)"""
    if update_user_skills(user_id, skills_data.skills):
        return {"msg": "User skills updated", "skills": skills_data.skills}
    raise HTTPException(status_code=404, detail="User not found")

# Removed duplicate /me endpoint to avoid route conflicts


@router.get("/moderators")
def list_moderators(current_user: dict = Depends(get_current_active_user)):
    """Get a list of all moderators with their skills"""
    moderators = get_all_moderators()
    return moderators
