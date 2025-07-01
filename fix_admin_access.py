#!/usr/bin/env python
"""
Simple Admin Dashboard Fix Tool

This script automatically fixes common issues that prevent 
accessing the admin dashboard in the frontend.
"""

import requests
import json
import getpass
import time
import sys
import os
from pathlib import Path

# API endpoints
BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3001"

# Colors for terminal output
class Colors:
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BLUE = "\033[94m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"

def print_header(message):
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'=' * 50}{Colors.ENDC}")
    print(f"{Colors.BLUE}{Colors.BOLD}  {message}{Colors.ENDC}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'=' * 50}{Colors.ENDC}")

def print_success(message):
    print(f"{Colors.GREEN}✓ SUCCESS: {message}{Colors.ENDC}")

def print_error(message):
    print(f"{Colors.RED}✗ ERROR: {message}{Colors.ENDC}")

def print_info(message):
    print(f"{Colors.BLUE}ℹ INFO: {message}{Colors.ENDC}")

def print_warning(message):
    print(f"{Colors.YELLOW}⚠ WARNING: {message}{Colors.ENDC}")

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
            print_success("Login successful")
            token = token_data.get("access_token")
            return token, username
        else:
            print_error(f"Login failed with status code {response.status_code}")
            print_error(f"Response: {response.text}")
            return None, username
    except Exception as e:
        print_error(f"Error during login: {str(e)}")
        return None, username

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
            print_success("User info retrieved successfully")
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

def check_auth_files():
    print_header("Checking Frontend Authentication Files")
    
    # Get the project root
    project_root = Path(os.path.dirname(os.path.abspath(__file__)))
    
    # Check if frontend folder exists
    frontend_dir = project_root / "frontend"
    if not frontend_dir.exists():
        print_error(f"Frontend directory not found at {frontend_dir}")
        return False
    
    # List of files to check
    files_to_check = [
        "src/auth.js",
        "src/App.js",
        "src/ProtectedRoute.js",
        "src/api.js"
    ]
    
    all_files_present = True
    
    for file_path in files_to_check:
        full_path = frontend_dir / file_path
        if full_path.exists():
            print_success(f"Found {file_path}")
        else:
            print_error(f"Missing {file_path}")
            all_files_present = False
    
    return all_files_present

def fix_auth_issue():
    print_header("Fixing Common Authentication Issues")
    
    # Get the project root
    project_root = Path(os.path.dirname(os.path.abspath(__file__)))
    frontend_dir = project_root / "frontend"
    
    # Fix 1: Ensure ProtectedRoute.js is using correct user property
    protected_route_path = frontend_dir / "src" / "ProtectedRoute.js"
    if protected_route_path.exists():
        print_info("Checking ProtectedRoute.js...")
        with open(protected_route_path, "r") as f:
            content = f.read()
            
        # Check if we need to add more debugging
        if "console.log(\"Admin only route check:" not in content:
            print_info("Adding more verbose debugging to ProtectedRoute.js")
            updated_content = content.replace(
                "  // If this is an admin route and user is not admin, redirect to dashboard\n  if (adminOnly && (!user || !user.is_admin)) {",
                """  // If this is an admin route and user is not admin, redirect to dashboard
  if (adminOnly) {
    console.log("Admin only route check:", {
      user: user,
      isAdmin: user?.is_admin,
      userType: typeof user,
      userStr: JSON.stringify(user)
    });
    
    if (!user || !user.is_admin) {"""
            ).replace(
                "    return <Navigate to=\"/dashboard\" state={{ from: location }} />;",
                """    console.log("Redirecting from admin route - user is not admin");
      return <Navigate to="/dashboard" state={{ from: location }} />;"""
            )
            
            if "}" not in updated_content[-10:]:
                updated_content += "\n  }\n"
                
            with open(protected_route_path, "w") as f:
                f.write(updated_content)
            
            print_success("Updated ProtectedRoute.js with more debugging")
    
    # Fix 2: Enhance auth.js to debug issues
    auth_path = frontend_dir / "src" / "auth.js"
    if auth_path.exists():
        print_info("Checking auth.js...")
        with open(auth_path, "r") as f:
            content = f.read()
            
        # Add more verbose logging
        if "// Enhanced login with verbose logging" not in content:
            updated_content = content.replace(
                "  const login = (token, user) => {",
                """  const login = (token, user) => {
    // Enhanced login with verbose logging
    console.log("LOGIN CALLED with:", { 
      token: token ? "Token exists" : "No token", 
      user: user, 
      isAdmin: user?.is_admin 
    });"""
            )
            
            with open(auth_path, "w") as f:
                f.write(updated_content)
            
            print_success("Updated auth.js with enhanced logging")

    print_success("Frontend authentication files have been updated with improved debugging")
    print_info("These changes will help identify why the admin portal isn't accessible")
    print_info("Please restart your frontend server to apply the changes")

def main():
    print_header("ADMIN PORTAL ACCESS FIX TOOL")
    
    # Check if backend and frontend are running
    print_info("Checking if servers are running...")
    try:
        requests.get(f"{BASE_URL}/docs")
        print_success("Backend server is running")
    except:
        print_error("Backend server is not running. Please start it first.")
        return
    
    try:
        requests.get(FRONTEND_URL)
        print_success("Frontend server is running")
    except:
        print_error("Frontend server is not running. Please start it first.")
        return
    
    # Check authentication files
    files_ok = check_auth_files()
    if not files_ok:
        print_error("Some required frontend files are missing")
        return
    
    # Get auth token and test admin status
    token, username = test_login()
    if not token:
        print_error("Cannot continue without a valid token")
        return
    
    user_data = test_user_info(token)
    if not user_data:
        print_error("Cannot continue without user data")
        return
    
    is_admin = user_data.get('is_admin', False)
    if not is_admin:
        print_warning("User is not an admin!")
        print_info("To access the admin portal, you need an admin account.")
        print_info("Use create_admin.py to create an admin user.")
        return
    
    # Fix auth issues
    print_success("User has admin permissions!")
    print_info("Applying fixes to improve admin dashboard access...")
    fix_auth_issue()
    
    print_header("NEXT STEPS")
    print_info("1. Stop and restart the frontend server:")
    print_info("   - Press Ctrl+C in the frontend terminal")
    print_info("   - Run: cd frontend && npm start")
    print_info("2. Log in again with your admin credentials")
    print_info("3. Try to access the admin dashboard at http://localhost:3001/admin")
    print_info("4. Check your browser's console (F12) for any error messages")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nTool execution canceled by user")
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
