from app.core.database import db
from app.schemas.user import UserCreate, ModeratorCreate
from app.core.security import get_password_hash
from datetime import datetime
from bson import ObjectId
from typing import List, Optional


def get_user_by_username(username: str):
    return db["users"].find_one({"username": username})


def get_user_by_email(email: str):
    return db["users"].find_one({"email": email})


def get_user_by_id(user_id: str):
    try:
        return db["users"].find_one({"_id": ObjectId(user_id)})
    except:
        return None


def create_user(user: UserCreate):
    try:
        print(f"[DEBUG] Creating user: {user.username}, {user.email}")
        print(f"[DEBUG] Database connection status: {db is not None}")
        print(f"[DEBUG] Users collection: {db['users']}")
        
        # Hash the password
        print(f"[DEBUG] Hashing password...")
        hashed_password = get_password_hash(user.password)
        print(f"[DEBUG] Password hashed successfully")
        
        user_dict = {
            "username": user.username,
            "email": user.email,
            "hashed_password": hashed_password,
            "is_active": True,
            "is_admin": False,
            "is_moderator": False,
            "skills": [],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # If it's a moderator creation, add skills
        if isinstance(user, ModeratorCreate):
            user_dict["is_moderator"] = True
            user_dict["skills"] = user.skills
        
        print(f"[DEBUG] User dict prepared: {user_dict['username']}, {user_dict['email']}")
        
        # Insert into database
        print(f"[DEBUG] Attempting to insert user into database...")
        result = db["users"].insert_one(user_dict)
        print(f"[DEBUG] Insert result: {result}")
        print(f"[DEBUG] Inserted ID: {result.inserted_id}")
        
        user_dict["_id"] = str(result.inserted_id)
        print(f"[DEBUG] User created successfully with ID: {user_dict['_id']}")
        
        # Verify the user was actually saved
        print(f"[DEBUG] Verifying user was saved...")
        saved_user = db["users"].find_one({"_id": result.inserted_id})
        print(f"[DEBUG] Verification result: {saved_user is not None}")
        
        return user_dict
    except Exception as e:
        print(f"[ERROR] Error in create_user: {str(e)}")
        print(f"[ERROR] Exception type: {type(e)}")
        import traceback
        print(f"[ERROR] Traceback: {traceback.format_exc()}")
        raise


def list_users(skip: int = 0, limit: int = 100):
    users = db["users"].find().skip(skip).limit(limit)
    return [{**u, "_id": str(u["_id"])} for u in users]


def set_user_active(user_id: str, is_active: bool):
    from bson import ObjectId

    result = db["users"].update_one(
        {"_id": ObjectId(user_id)}, {"$set": {"is_active": is_active}}
    )
    return result.modified_count > 0


def set_user_admin(user_id: str, is_admin: bool):
    from bson import ObjectId

    result = db["users"].update_one(
        {"_id": ObjectId(user_id)}, {"$set": {"is_admin": is_admin}}
    )
    return result.modified_count > 0


def set_user_moderator(user_id: str, is_moderator: bool, skills: List[str] = None):
    """Set or remove moderator role for a user, optionally updating skills"""
    try:
        print(f"[DEBUG] Setting user {user_id} as moderator: {is_moderator}, skills: {skills}")
        
        update_fields = {
            "is_moderator": is_moderator,
            "updated_at": datetime.utcnow()
        }
        
        # If skills are provided, update them
        if skills is not None:
            update_fields["skills"] = skills
            print(f"[DEBUG] Updating skills to: {skills}")
        
        # Make sure we have a valid ObjectId
        try:
            object_id = ObjectId(user_id)
        except Exception as e:
            print(f"[ERROR] Invalid ObjectId '{user_id}': {e}")
            return False
            
        # Perform the update
        result = db["users"].update_one(
            {"_id": object_id},
            {"$set": update_fields}
        )
        
        success = result.modified_count > 0
        print(f"[DEBUG] Update result: {success}, modified count: {result.modified_count}")
        
        # Double-check if the update was successful
        updated_user = db["users"].find_one({"_id": object_id})
        if updated_user:
            print(f"[DEBUG] User after update - is_moderator: {updated_user.get('is_moderator')}, skills: {updated_user.get('skills')}")
        else:
            print(f"[DEBUG] Could not find user after update")
            
        return success
    except Exception as e:
        print(f"[ERROR] Error updating user moderator status: {e}")
        import traceback
        print(f"[ERROR] Traceback: {traceback.format_exc()}")
        return False


def update_user_skills(user_id: str, skills: List[str]):
    """Update skills for a user/moderator"""
    try:
        print(f"[DEBUG] Updating skills for user {user_id}: {skills}")
        
        # Make sure we have a valid ObjectId
        try:
            object_id = ObjectId(user_id)
        except Exception as e:
            print(f"[ERROR] Invalid ObjectId '{user_id}': {e}")
            return False
        
        # Perform the update
        result = db["users"].update_one(
            {"_id": object_id},
            {"$set": {"skills": skills, "updated_at": datetime.utcnow()}}
        )
        
        success = result.modified_count > 0
        print(f"[DEBUG] Skills update result: {success}, modified count: {result.modified_count}")
        
        # If no modification was made, check if the document exists and skills were the same
        if result.matched_count > 0 and result.modified_count == 0:
            user = db["users"].find_one({"_id": object_id})
            if user and user.get("skills") == skills:
                print(f"[DEBUG] Skills were already set to {skills}, no update needed")
                return True
                
        return success
    except Exception as e:
        print(f"[ERROR] Error updating user skills: {e}")
        import traceback
        print(f"[ERROR] Traceback: {traceback.format_exc()}")
        return False


def get_moderators_with_skills(required_skills: List[str], active_only: bool = True):
    """Find moderators with matching skills"""
    query = {"is_moderator": True}
    
    if active_only:
        query["is_active"] = True
    
    if required_skills and len(required_skills) > 0:
        # Create OR conditions for each skill
        skill_conditions = []
        for skill in required_skills:
            # Create regex pattern for partial matches
            pattern = f".*{skill}.*"
            skill_conditions.append({"skills": {"$regex": pattern, "$options": "i"}})
        
        # Add the OR condition to the query
        if skill_conditions:
            query["$or"] = skill_conditions
    
    moderators = list(db["users"].find(query))
    
    # Transform the results
    return [{**m, "_id": str(m["_id"])} for m in moderators]


def get_all_users():
    try:
        users = list(db["users"].find({}, {"password": 0}))  # Exclude passwords
        return users
    except Exception as e:
        raise Exception(f"Error fetching users: {str(e)}")


def get_all_moderators():
    """Get all users with moderator role"""
    try:
        moderators = list(db["users"].find(
            {"is_moderator": True}, 
            {"hashed_password": 0}  # Exclude password
        ))
        
        # Convert ObjectId to string for all moderators
        for mod in moderators:
            if "_id" in mod and not isinstance(mod["_id"], str):
                mod["_id"] = str(mod["_id"])
                
            # Count assigned tickets for each moderator
            mod["assigned_tickets"] = db["tickets"].count_documents({
                "assigned_to_id": mod["_id"],
                "status": {"$ne": "closed"}
            })
        
        return moderators
    except Exception as e:
        print(f"[ERROR] Error fetching moderators: {str(e)}")
        return []
