#!/usr/bin/env python
"""
Admin Portal Access Test

This script tests if you can access the admin portal by checking:
1. Login credentials
2. User info and admin status
3. Admin API endpoint access
"""

import requests
import json
import getpass
import sys
import os

# API endpoints
BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3001"

def print_header(message):
    print("\n" + "=" * 50)
    print(f"  {message}")
    print("=" * 50)

def print_success(message):
    print(f"✅ SUCCESS: {message}")

def print_error(message):
    print(f"❌ ERROR: {message}")

def print_info(message):
    print(f"ℹ️ INFO: {message}")

def print_json(data):
    print(json.dumps(data, indent=2))

def test_login():
    print_header("Testing Login API")
    
    username = input("Enter username: ")
    password = getpass.getpass("Enter password: ")
    
    data = {
        "username": username,
        "password": password
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login", 
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            token_data = response.json()
            print_success(f"Login successful")
            token = token_data.get("access_token")
            return token
        else:
            print_error(f"Login failed with status code {response.status_code}")
            print_error(f"Response: {response.text}")
            return None
    except Exception as e:
        print_error(f"Error during login: {str(e)}")
        return None

def test_user_info(token):
    print_header("Testing /users/me API")
    
    if not token:
        print_error("No token available, skipping test")
        return None
        
    try:
        response = requests.get(
            f"{BASE_URL}/users/me", 
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            user_data = response.json()
            print_success(f"User info retrieved successfully")
            print_info(f"Username: {user_data.get('username')}")
            print_info(f"Email: {user_data.get('email')}")
            print_info(f"Is Admin: {user_data.get('is_admin')}")
            return user_data
        else:
            print_error(f"Failed to get user info with status code {response.status_code}")
            print_error(f"Response: {response.text}")
            return None
    except Exception as e:
        print_error(f"Error getting user info: {str(e)}")
        return None

def main():
    print_header("ADMIN PORTAL ACCESS TEST")
    
    # Test login
    token = test_login()
    if not token:
        print_error("Cannot continue without a valid token")
        return
    
    # Test user info
    user_data = test_user_info(token)
    if not user_data:
        print_error("Cannot continue without user data")
        return
    
    # Check admin permissions
    is_admin = user_data.get('is_admin', False)
    
    if is_admin:
        print_success("User has admin permissions!")
        print_info(f"You should be able to access the admin portal at {FRONTEND_URL}/admin")
        print_info("If you still cannot access it, possible issues include:")
        print_info("1. Frontend routing issue - check App.js and ProtectedRoute.js")
        print_info("2. Authentication state not persisting - check auth.js")
        print_info("3. CORS issues - check browser console for errors")
    else:
        print_error("User is NOT an admin")
        print_info("To use the admin portal, you need an admin account.")
        print_info("Create an admin user with the create_admin.py script.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nTest canceled by user")
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
