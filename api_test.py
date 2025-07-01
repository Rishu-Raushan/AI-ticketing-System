"""
API Testing Script for AI Ticket System
This script demonstrates using the new API endpoints for ticket analysis, moderator management, etc.

Set USE_GEMINI_FALLBACK=true in .env if you don't have a working Gemini API setup.
"""

import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
BASE_URL = "http://localhost:8000"
ACCESS_TOKEN = None

# Test user credentials
TEST_ADMIN = {"username": "admin", "password": "admin123"}
TEST_USER = {"username": "testuser", "password": "test123"}
TEST_MODERATOR = {"username": "mod_python", "email": "mod@example.com", "password": "mod123", "skills": ["python", "database", "api"]}

def print_response(response, description):
    """Print a formatted API response"""
    print(f"\n--- {description} ---")
    print(f"Status Code: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(f"Response: {response.text}")
    print("-" * 50)

def login(username, password):
    """Log in and get access token"""
    global ACCESS_TOKEN
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"username": username, "password": password}
    )
    if response.status_code == 200:
        data = response.json()
        ACCESS_TOKEN = data.get("access_token")
        print(f"Successfully logged in as {username}")
        return True
    else:
        print(f"Login failed for {username}: {response.status_code}")
        print(response.text)
        return False

def api_call(method, endpoint, data=None, params=None):
    """Make an authenticated API call"""
    headers = {}
    if ACCESS_TOKEN:
        headers["Authorization"] = f"Bearer {ACCESS_TOKEN}"
    
    url = f"{BASE_URL}{endpoint}"
    response = None
    
    if method.lower() == "get":
        response = requests.get(url, headers=headers, params=params)
    elif method.lower() == "post":
        response = requests.post(url, headers=headers, json=data)
    elif method.lower() == "put":
        response = requests.put(url, headers=headers, json=data)
    
    return response

def test_create_moderator():
    """Test creating a new moderator"""
    response = api_call("post", "/users/moderator/create", data=TEST_MODERATOR)
    print_response(response, "Create Moderator")
    return response.json() if response.status_code == 200 else None

def test_update_skills():
    """Test updating moderator skills"""
    # First get the user ID
    response = api_call("get", "/users/admin/list")
    if response.status_code != 200:
        print("Failed to get user list")
        return
    
    users = response.json()
    moderator = next((u for u in users if u.get("username") == TEST_MODERATOR["username"]), None)
    if not moderator:
        print("Could not find test moderator in user list")
        return
    
    user_id = moderator.get("_id")
    new_skills = {"skills": ["python", "docker", "kubernetes", "automation"]}
    
    response = api_call("post", f"/users/admin/{user_id}/update-skills", data=new_skills)
    print_response(response, "Update Moderator Skills")

def test_ai_analyze_ticket():
    """Test the AI ticket analysis endpoint"""
    ticket_data = {
        "title": "Server keeps crashing under load",
        "description": "Our production server running Node.js keeps crashing whenever we have more than 500 concurrent users. We've checked the logs and see memory allocation errors. This is urgent as it's affecting our customers right now."
    }
    
    response = api_call("post", "/ai/analyze-ticket", data=ticket_data)
    print_response(response, "AI Ticket Analysis")

def test_create_ticket_with_analysis():
    """Test creating a ticket that gets analyzed and assigned"""
    ticket_data = {
        "title": "Database connection timeout",
        "description": "The application is experiencing intermittent database connection timeouts. We're using MongoDB Atlas and the connection string seems correct, but every few minutes we get timeouts. This has started happening after the latest deployment."
    }
    
    response = api_call("post", "/tickets/", data=ticket_data)
    print_response(response, "Create Ticket With Auto-Analysis")
    
    # Wait a moment and then check the updated ticket
    import time
    time.sleep(2)
    
    if response.status_code == 200:
        ticket_id = response.json().get("_id")
        # Search for this ticket to see its updated state
        params = {"keyword": "Database connection timeout"}
        response = api_call("get", "/tickets/search", params=params)
        print_response(response, "Search For Created Ticket (After Analysis)")


def test_search_tickets():
    """Test searching tickets with various filters"""
    # By priority
    params = {"priority": "high"}
    response = api_call("get", "/tickets/search", params=params)
    print_response(response, "Search Tickets by High Priority")
    
    # By skill
    params = {"skill": "database"}
    response = api_call("get", "/tickets/search", params=params)
    print_response(response, "Search Tickets by Database Skill")
    
    # By ticket type
    params = {"ticket_type": "bug"}
    response = api_call("get", "/tickets/search", params=params)
    print_response(response, "Search Tickets by Bug Type")


def run_tests():
    """Run all tests"""
    # First login as admin
    if not login(TEST_ADMIN["username"], TEST_ADMIN["password"]):
        print("Could not login as admin, trying to register first...")
        # You might want to add registration logic here
    
    # Test moderator management
    test_create_moderator()
    test_update_skills()
    
    # Test AI features
    test_ai_analyze_ticket()
    test_create_ticket_with_analysis()
    
    # Test advanced search
    test_search_tickets()


if __name__ == "__main__":
    run_tests()
