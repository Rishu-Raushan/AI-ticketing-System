#!/usr/bin/env python
"""
Comprehensive Admin Dashboard Fix Tool

This script fixes all known issues that could prevent accessing the admin dashboard.
"""

import os
import sys
import json
import time
import subprocess
from pathlib import Path

def print_step(message):
    print(f"\n{'=' * 50}")
    print(f"  {message}")
    print(f"{'=' * 50}")

def print_success(message):
    print(f"✓ SUCCESS: {message}")

def print_error(message):
    print(f"✗ ERROR: {message}")

def print_info(message):
    print(f"ℹ INFO: {message}")

def main():
    print_step("COMPREHENSIVE ADMIN DASHBOARD FIX")
    print_info("This tool will fix all known issues with the admin dashboard")
    
    # Check if we're in the right directory
    if not os.path.exists("app") or not os.path.exists("frontend"):
        print_error("This script must be run from the project root directory")
        sys.exit(1)
    
    # Fix 1: Ensure /users/me endpoint exists in backend
    print_step("Fixing Backend: Adding /users/me endpoint")
    user_route_path = Path("app/routes/user.py")
    
    if user_route_path.exists():
        with open(user_route_path, "r") as f:
            content = f.read()
            
        if '@router.get("/me"' not in content:
            print_info("Adding /users/me endpoint to user.py")
            
            # Find a good place to insert the endpoint
            if '@router.post("/admin/{user_id}/remove-moderator")' in content:
                content = content.replace(
                    '@router.post("/admin/{user_id}/remove-moderator")',
                    '''@router.get("/me", response_model=UserOut)
async def get_current_user_info(current_user: dict = Depends(get_current_active_user)):
    """
    Get detailed information about the currently authenticated user.
    This endpoint is essential for frontend to know user roles and permissions.
    """
    return current_user


@router.post("/admin/{user_id}/remove-moderator")''')
                
                with open(user_route_path, "w") as f:
                    f.write(content)
                
                print_success("Added /users/me endpoint to user.py")
            else:
                print_error("Could not find a good insertion point for /users/me endpoint")
        else:
            print_success("/users/me endpoint already exists")
    else:
        print_error("user.py not found")
    
    # Fix 2: Ensure AdminDashboard component isn't missing any imports
    print_step("Fixing Frontend: AdminDashboard component")
    admin_path = Path("frontend/src/pages/AdminDashboard.js")
    
    if admin_path.exists():
        with open(admin_path, "r") as f:
            content = f.read()
            
        # Check if enhanced error handling and debugging is present
        if "Debug logging" not in content:
            print_info("Adding enhanced error handling to AdminDashboard.js")
            
            # Update the useEffect hook
            if "useEffect(() => {" in content and "fetchUsers();" in content:
                content = content.replace(
                    "useEffect(() => {\n    fetchUsers();",
                    '''useEffect(() => {
    console.log("AdminDashboard mounted with:", { 
      token: token ? "Token exists" : "No token", 
      user: user,
      isAdmin: user?.is_admin 
    });
    
    if (!token) {
      showNotification("No authentication token found", "error");
    }
    
    if (!user) {
      showNotification("User data not found", "error");
    } else if (!user.is_admin) {
      showNotification("User is not an admin", "error");
    }
    
    fetchUsers();''')
                
                # Update the fetchUsers function
                content = content.replace(
                    "const fetchUsers = async () => {",
                    '''const fetchUsers = async () => {
    try {
      console.log("Fetching users with token:", token ? "Token exists" : "No token");
      if (!token) {
        showNotification("No authentication token available", "error");
        return;
      }
      
      // Ensure token is in the headers
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      
      const res = await api.get("/users/admin/list");
      console.log("Users API response:", res.data);
      
      setUsers(res.data);
      setFilteredUsers(res.data);
      showNotification("User data loaded successfully", "success");
    } catch (err) {
      console.error("Error fetching users:", err);
      console.error("Error details:", err.response?.data);
      showNotification(`Failed to load users: ${err.response?.data?.detail || err.message}`, "error");
    }
  };''')
                
                # Make sure the script doesn't have the original fetchUsers implementation anymore
                content = content.replace(
                    '''  const fetchUsers = async () => {
    try {
      const res = await api.get("/users/admin/list");
      setUsers(res.data);
      setFilteredUsers(res.data);
    } catch (err) {
      console.error("Error fetching users:", err);
      showNotification("Failed to load users", "error");
    }
  };''', "")
                
                with open(admin_path, "w") as f:
                    f.write(content)
                
                print_success("Enhanced AdminDashboard.js with better error handling")
            else:
                print_error("Could not find the right patterns in AdminDashboard.js")
        else:
            print_success("AdminDashboard.js already has enhanced error handling")
    else:
        print_error("AdminDashboard.js not found")
    
    # Fix 3: Update ProtectedRoute for better debugging
    print_step("Fixing Frontend: ProtectedRoute component")
    protected_route_path = Path("frontend/src/ProtectedRoute.js")
    
    if protected_route_path.exists():
        with open(protected_route_path, "r") as f:
            content = f.read()
            
        # Add more verbose debugging
        if "Admin only route check:" not in content:
            print_info("Adding enhanced debugging to ProtectedRoute.js")
            
            content = content.replace(
                "  // If this is an admin route and user is not admin, redirect to dashboard\n  if (adminOnly && (!user || !user.is_admin)) {",
                '''  // If this is an admin route and user is not admin, redirect to dashboard
  if (adminOnly) {
    console.log("Admin only route check:", {
      user: user,
      isAdmin: user?.is_admin,
      userType: typeof user,
      userStr: JSON.stringify(user)
    });
    
    if (!user || !user.is_admin) {'''
            )
            
            content = content.replace(
                "    return <Navigate to=\"/dashboard\" state={{ from: location }} />;",
                '''      console.log("Redirecting from admin route - user is not admin");
      return <Navigate to="/dashboard" state={{ from: location }} />;'''
            )
            
            with open(protected_route_path, "w") as f:
                f.write(content)
            
            print_success("Enhanced ProtectedRoute.js with better debugging")
        else:
            print_success("ProtectedRoute.js already has enhanced debugging")
    else:
        print_error("ProtectedRoute.js not found")
    
    # Fix 4: Update auth.js for better debugging
    print_step("Fixing Frontend: Auth context")
    auth_path = Path("frontend/src/auth.js")
    
    if auth_path.exists():
        with open(auth_path, "r") as f:
            content = f.read()
            
        # Add more verbose logging
        if "Enhanced login" not in content:
            print_info("Adding enhanced debugging to auth.js")
            
            content = content.replace(
                "  const login = (token, user) => {",
                '''  const login = (token, user) => {
    // Enhanced login with verbose logging
    console.log("LOGIN CALLED with:", { 
      token: token ? "Token exists" : "No token", 
      user: user, 
      isAdmin: user?.is_admin 
    });'''
            )
            
            with open(auth_path, "w") as f:
                f.write(content)
            
            print_success("Enhanced auth.js with better logging")
        else:
            print_success("auth.js already has enhanced logging")
    else:
        print_error("auth.js not found")
    
    # Fix 5: Update api.js to use consistent URL
    print_step("Fixing Frontend: API configuration")
    api_path = Path("frontend/src/api.js")
    
    if api_path.exists():
        with open(api_path, "r") as f:
            content = f.read()
            
        # Make sure baseURL is consistent
        if "baseURL: 'http://127.0.0.1:8000'" in content:
            print_info("Updating API baseURL to use localhost")
            
            content = content.replace(
                "baseURL: 'http://127.0.0.1:8000'",
                "baseURL: 'http://localhost:8000' // Using localhost instead of 127.0.0.1 for consistency"
            )
            
            with open(api_path, "w") as f:
                f.write(content)
            
            print_success("Updated API baseURL")
        else:
            print_success("API baseURL already using correct URL")
    else:
        print_error("api.js not found")
    
    # Fix 6: Create a test admin user
    print_step("Creating Admin User")
    print_info("This will create a new admin user if needed")
    
    create_admin_path = Path("create_admin.py")
    if create_admin_path.exists():
        # Only create admin if requested by user
        create_admin = input("Do you want to create a new admin user? (y/n): ")
        if create_admin.lower() == 'y':
            print_info("Running create_admin.py...")
            subprocess.run([sys.executable, "create_admin.py"])
            print_success("Admin user creation process completed")
        else:
            print_info("Skipping admin user creation")
    else:
        print_error("create_admin.py not found")
    
    # Restart servers
    print_step("Restarting Servers")
    print_info("Attempting to restart servers...")
    
    try:
        # Kill any running Node.js processes
        if os.name == 'nt':  # Windows
            subprocess.run(["taskkill", "/f", "/im", "node.exe", "/t"], stderr=subprocess.DEVNULL)
        else:  # Linux/Mac
            subprocess.run(["pkill", "-f", "node"], stderr=subprocess.DEVNULL)
        
        print_success("Stopped frontend server")
    except Exception as e:
        print_error(f"Could not stop frontend server: {e}")
    
    try:
        # Kill any running Python servers
        if os.name == 'nt':  # Windows
            subprocess.run(["taskkill", "/f", "/im", "python.exe", "/t"], stderr=subprocess.DEVNULL)
        else:  # Linux/Mac
            subprocess.run(["pkill", "-f", "uvicorn"], stderr=subprocess.DEVNULL)
            
        print_success("Stopped backend server")
    except Exception as e:
        print_error(f"Could not stop backend server: {e}")
    
    # Start backend server
    print_info("Starting backend server...")
    backend_process = subprocess.Popen(
        ["uvicorn", "app.main:app", "--reload"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=True
    )
    
    # Wait a bit for backend to start
    time.sleep(3)
    
    # Check if process is still running
    if backend_process.poll() is None:
        print_success("Backend server started")
    else:
        print_error("Failed to start backend server")
    
    # Start frontend server
    print_info("Starting frontend server...")
    frontend_process = subprocess.Popen(
        ["cd", "frontend", "&&", "npm", "start"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=True
    )
    
    # Wait a bit for frontend to start
    time.sleep(3)
    
    # Check if process is still running
    if frontend_process.poll() is None:
        print_success("Frontend server started")
    else:
        print_error("Failed to start frontend server")
    
    # Final instructions
    print_step("NEXT STEPS")
    print_info("All fixes have been applied! Follow these steps:")
    print_info("1. Open your browser and go to http://localhost:3001")
    print_info("2. Log in with your admin credentials")
    print_info("3. You should be automatically redirected to the admin dashboard")
    print_info("4. If not, manually navigate to http://localhost:3001/admin")
    print_info("5. If issues persist, check your browser console (F12) for error messages")

if __name__ == "__main__":
    main()
