from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional

class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str
    
class ModeratorCreate(UserCreate):
    skills: List[str]

class UserOut(UserBase):
    id: str = Field(..., alias="_id")
    is_active: bool
    is_admin: bool
    is_moderator: bool = False
    skills: List[str] = []

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True

class UserSkillsUpdate(BaseModel):
    skills: List[str]
