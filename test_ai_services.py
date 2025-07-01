"""
AI Services Test Script

This script tests the AI services without running the full FastAPI server.
It helps diagnose issues with Gemini AI configuration separately from the API.

Usage:
    python test_ai_services.py
"""

import asyncio
import json
import os
from dotenv import load_dotenv

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

async def test_gemini_service():
    print(f"{Colors.HEADER}{Colors.BOLD}AI SERVICES TEST{Colors.END}")
    print("=" * 50)
    
    # Load environment variables
    print(f"{Colors.BLUE}Loading environment variables...{Colors.END}")
    load_dotenv()
    
    # Check for Google credentials
    google_creds_path = os.getenv("GOOGLE_CREDENTIALS_PATH") or os.getenv("GOOGLE_CREDENTIAL_PATH")
    if not google_creds_path:
        print(f"{Colors.RED}[ERROR] GOOGLE_CREDENTIALS_PATH environment variable is not set!{Colors.END}")
        return False
    
    if not os.path.exists(google_creds_path):
        print(f"{Colors.RED}[ERROR] Google credentials file not found at: {google_creds_path}{Colors.END}")
        return False
    
    print(f"{Colors.GREEN}[OK] Google credentials file found at: {google_creds_path}{Colors.END}")
    
    # Check other required environment variables
    project_id = os.getenv("PROJECT_ID")
    if not project_id:
        print(f"{Colors.RED}[ERROR] PROJECT_ID environment variable is not set!{Colors.END}")
        return False
    
    print(f"{Colors.GREEN}[OK] PROJECT_ID: {project_id}{Colors.END}")
    
    # Check if fallback mode is enabled
    use_fallback = os.getenv("USE_GEMINI_FALLBACK", "false").lower() == "true"
    if use_fallback:
        print(f"{Colors.YELLOW}[WARNING] Gemini AI fallback mode is enabled. Will use mock implementation.{Colors.END}")
    
    # Import Gemini service functions
    try:
        print(f"{Colors.BLUE}Importing Gemini service...{Colors.END}")
        from app.services.gemini_service import get_gemini_suggestion, analyze_ticket_content
        print(f"{Colors.GREEN}[OK] Gemini service imported successfully{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[ERROR] Failed to import Gemini service: {str(e)}{Colors.END}")
        return False
    
    # Test ticket analysis
    print(f"\n{Colors.BLUE}{Colors.BOLD}Testing ticket analysis...{Colors.END}")
    try:
        test_ticket = {
            "title": "Test ticket for AI analysis",
            "description": "This is a test ticket to check if the Gemini AI service is working properly."
        }
        
        print(f"{Colors.YELLOW}Analyzing test ticket...{Colors.END}")
        result = await analyze_ticket_content(test_ticket["title"], test_ticket["description"])
        
        print(f"{Colors.GREEN}[SUCCESS] Ticket analysis completed!{Colors.END}")
        print(f"  Priority: {result['priority']}")
        print(f"  Ticket type: {result['ticket_type']}")
        print(f"  Required skills: {', '.join(result['required_skills'])}")
        print(f"  AI notes: {result['notes'][:100]}..." if len(result['notes']) > 100 else f"  AI notes: {result['notes']}")
    except Exception as e:
        print(f"{Colors.RED}[ERROR] Ticket analysis failed: {str(e)}{Colors.END}")
        return False
    
    # Test suggestion generation
    print(f"\n{Colors.BLUE}{Colors.BOLD}Testing suggestion generation...{Colors.END}")
    try:
        test_problem = "Application returns 404 error when accessing the login page"
        
        print(f"{Colors.YELLOW}Generating suggestion for test problem...{Colors.END}")
        suggestion = get_gemini_suggestion(test_problem)
        
        print(f"{Colors.GREEN}[SUCCESS] Suggestion generated!{Colors.END}")
        print(f"  Suggestion: {suggestion[:100]}..." if len(suggestion) > 100 else f"  Suggestion: {suggestion}")
    except Exception as e:
        print(f"{Colors.RED}[ERROR] Suggestion generation failed: {str(e)}{Colors.END}")
        return False
    
    print(f"\n{Colors.GREEN}{Colors.BOLD}All AI services tests completed successfully!{Colors.END}")
    return True

if __name__ == "__main__":
    asyncio.run(test_gemini_service())
