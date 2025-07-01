#!/usr/bin/env python
"""
Admin User Creation Script

This script creates an admin user directly in the database,
bypassing the need for an existing admin account.

Usage:
    python create_admin.py

You will be prompted for the admin username, email, and password.
"""

import os
import sys
from getpass import getpass
import asyncio
from datetime import datetime
from dotenv import load_dotenv
from pymongo import MongoClient
from pydantic import EmailStr, ValidationError
import re

# Import password hashing function from app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from app.core.security import get_password_hash
except ImportError:
    print("Error: Unable to import password hashing function. Make sure app/core/security.py exists.")
    sys.exit(1)

# ANSI Colors for better CLI experience
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def validate_email(email):
    """Simple email validation"""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

def validate_username(username):
    """Username validation: letters, numbers, underscores, 3-30 chars"""
    pattern = r'^[a-zA-Z0-9_]{3,30}$'
    return re.match(pattern, username) is not None

def validate_password(password):
    """Password validation: at least 8 chars, with letters and numbers"""
    if len(password) < 8:
        return False
    if not any(c.isalpha() for c in password):
        return False
    if not any(c.isdigit() for c in password):
        return False
    return True

async def create_admin_user():
    print(f"{Colors.BOLD}===== Admin User Creation Tool ====={Colors.END}")
    
    # Load environment variables
    print(f"{Colors.BLUE}Loading environment variables...{Colors.END}")
    load_dotenv()
    
    # Get MongoDB connection URL from environment variables
    mongodb_url = os.getenv("MONGODB_URL")
    mongodb_db = os.getenv("MONGODB_DB", "ai_ticket_db_v1")
    
    if not mongodb_url:
        print(f"{Colors.RED}Error: MONGODB_URL environment variable is not set!{Colors.END}")
        print("Please check your .env file.")
        return
    
    print(f"{Colors.GREEN}MongoDB configuration loaded.{Colors.END}")
    
    # Get admin user details with validation
    print(f"\n{Colors.BOLD}Please enter the admin user details:{Colors.END}")
    
    # Username validation
    while True:
        username = input("Username: ").strip()
        if not validate_username(username):
            print(f"{Colors.YELLOW}Username must be 3-30 characters and contain only letters, numbers, and underscores.{Colors.END}")
            continue
        break
    
    # Email validation
    while True:
        email = input("Email: ").strip()
        if not validate_email(email):
            print(f"{Colors.YELLOW}Please enter a valid email address.{Colors.END}")
            continue
        break
    
    # Password validation
    while True:
        password = getpass("Password (min 8 chars, must include letters and numbers): ")
        if not validate_password(password):
            print(f"{Colors.YELLOW}Password must be at least 8 characters and include both letters and numbers.{Colors.END}")
            continue
        
        confirm_password = getpass("Confirm password: ")
        if password != confirm_password:
            print(f"{Colors.YELLOW}Passwords do not match. Please try again.{Colors.END}")
            continue
        break
    
    try:
        # Connect to MongoDB
        print(f"\n{Colors.BLUE}Connecting to MongoDB...{Colors.END}")
        client = MongoClient(mongodb_url)
        db = client[mongodb_db]
        
        # Check if user already exists
        existing_user = db["users"].find_one({"$or": [{"username": username}, {"email": email}]})
        if existing_user:
            print(f"{Colors.RED}Error: A user with this username or email already exists!{Colors.END}")
            return
        
        # Hash the password
        hashed_password = get_password_hash(password)
        
        # Create admin user document
        admin_user = {
            "username": username,
            "email": email,
            "hashed_password": hashed_password,
            "is_active": True,
            "is_admin": True,  # Set admin privilege
            "is_moderator": False,
            "skills": [],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Insert into database
        result = db["users"].insert_one(admin_user)
        
        if result.inserted_id:
            print(f"\n{Colors.GREEN}{Colors.BOLD}Success! Admin user created successfully.{Colors.END}")
            print(f"Username: {username}")
            print(f"User ID: {result.inserted_id}")
            
            # Verify the user was actually saved
            saved_user = db["users"].find_one({"_id": result.inserted_id})
            if saved_user:
                print(f"{Colors.GREEN}Verified: User exists in database.{Colors.END}")
            else:
                print(f"{Colors.YELLOW}Warning: Could not verify user in database. Please check manually.{Colors.END}")
                
        else:
            print(f"{Colors.RED}Error: Failed to create admin user!{Colors.END}")
    
    except Exception as e:
        print(f"{Colors.RED}Error: {str(e)}{Colors.END}")
    
    finally:
        # Close MongoDB connection if it was opened
        if 'client' in locals():
            client.close()
            print(f"{Colors.BLUE}MongoDB connection closed.{Colors.END}")

if __name__ == "__main__":
    asyncio.run(create_admin_user())
