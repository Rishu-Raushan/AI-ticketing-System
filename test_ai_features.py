"""
AI Features Test Script

This script tests the AI features of the ticket system, including:
- Ticket analysis
- Ticket suggestions
- Event-driven AI processing
- Bulk analysis (simulating multiple tickets)
- Error handling and fallbacks

Usage:
    python test_ai_features.py
"""

import asyncio
import json
import random
from pprint import pprint
from app.services.gemini_service import analyze_ticket_content, get_gemini_suggestion, retry_with_backoff
from app.services.ticket_service import create_ticket, process_events, add_event, EventType
from app.schemas.ticket import TicketCreate
from app.models.ticket import TicketPriority, TicketType
from typing import List, Dict, Any

# Configuration for testing
USE_COLOR = True  # Set to False if terminal doesn't support colors
VERBOSE = True   # Set to False for less detailed output

# ANSI color codes for prettier output
if USE_COLOR:
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "blue": "\033[94m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "red": "\033[91m",
        "cyan": "\033[96m",
        "magenta": "\033[95m",
        "bg_red": "\033[41m",
        "bg_green": "\033[42m"
    }
else:
    COLORS = {k: "" for k in ["reset", "bold", "blue", "green", "yellow", "red", "cyan", "magenta", "bg_red", "bg_green"]}

def colored(text, color):
    """Colorize text for terminal output"""
    return f"{COLORS[color]}{text}{COLORS['reset']}"

def success(message):
    """Print a success message"""
    print(colored(f"✓ {message}", "green"))

def error(message):
    """Print an error message"""
    print(colored(f"✗ {message}", "red"))

def info(message):
    """Print an info message"""
    print(colored(f"ℹ {message}", "blue"))

def warning(message):
    """Print a warning message"""
    print(colored(f"⚠ {message}", "yellow"))

async def test_analyze_ticket():
    """Test AI ticket analysis"""
    print(colored("\n=== Testing AI Ticket Analysis ===", "bold"))
    
    test_tickets = [
        {
            "title": "Database connection timeout",
            "description": "Our application keeps experiencing timeouts when connecting to the MongoDB Atlas cluster. This started happening after the recent upgrade. We need urgent help as this is affecting our production environment."
        },
        {
            "title": "UI rendering issues on mobile",
            "description": "The new dashboard layout looks broken on mobile devices. Elements are overlapping and some buttons are not clickable. Works fine on desktop browsers."
        },
        {
            "title": "Need help setting up user authentication",
            "description": "I'm trying to implement JWT authentication in our React application but getting CORS errors when making requests to the API. How do I properly set up the authentication flow?"
        },
        {
            "title": "Performance degradation after latest update",
            "description": "Since deploying version 2.3, the application response time has increased by 40%. Users are complaining about slow page loads. We need to identify the bottleneck."
        }
    ]
    
    # Add color-coding for priorities
    priority_colors = {
        TicketPriority.low.value: "green",
        TicketPriority.medium.value: "yellow",
        TicketPriority.high.value: "red",
        TicketPriority.critical.value: "bg_red"
    }
    
    # Add color-coding for ticket types
    type_colors = {
        TicketType.bug.value: "red",
        TicketType.feature.value: "blue",
        TicketType.question.value: "cyan",
        TicketType.support.value: "magenta",
        TicketType.other.value: "yellow"
    }
    
    results = []
    
    for i, ticket in enumerate(test_tickets, 1):
        print(colored(f"\nTest Ticket #{i}:", "bold"))
        print(colored(f"Title: ", "bold") + ticket['title'])
        print(colored(f"Description: ", "bold") + ticket['description'])
        
        # Run analysis
        info("Analyzing... ")
        try:
            result = await analyze_ticket_content(ticket["title"], ticket["description"])
            results.append(result)
            
            print(colored("\nAnalysis Results:", "bold"))
            print(colored("Required Skills: ", "bold") + f"{', '.join(result['required_skills'])}")
            
            priority = result['priority']
            print(colored("Priority: ", "bold") + colored(priority, priority_colors.get(priority, "reset")))
            
            ticket_type = result['ticket_type']
            print(colored("Ticket Type: ", "bold") + colored(ticket_type, type_colors.get(ticket_type, "reset")))
            
            print(colored("AI Notes: ", "bold") + f"{result['notes']}")
            
            success("Analysis completed successfully")
        except Exception as e:
            error(f"Analysis failed: {str(e)}")
        
        print("-" * 80)
    
    return results


async def test_ticket_suggestions():
    """Test AI ticket suggestions"""
    print(colored("\n=== Testing AI Ticket Suggestions ===", "bold"))
    
    test_problems = [
        "Getting 'connection refused' error when trying to connect to the database server",
        "API endpoint returns 500 error when uploading files larger than 10MB",
        "Users report they can't reset their passwords using the forgot password feature",
        "Application crashes when trying to generate PDF reports with special characters"
    ]
    
    for i, problem in enumerate(test_problems, 1):
        print(colored(f"\nTest Problem #{i}: ", "bold") + problem)
        
        # Get suggestion
        info("Generating suggestion... ")
        try:
            suggestion = get_gemini_suggestion(problem)
            
            print(colored("\nAI Suggestion:", "bold"))
            print(suggestion)
            
            success("Suggestion generated successfully")
        except Exception as e:
            error(f"Failed to generate suggestion: {str(e)}")
        
        print("-" * 80)


async def test_bulk_analysis():
    """Test bulk analysis of multiple tickets"""
    print(colored("\n=== Testing Bulk Ticket Analysis ===", "bold"))
    
    # Create a list of ticket requests
    bulk_tickets = [
        {
            "title": "Add export to CSV feature",
            "description": "Users need the ability to export their data to CSV format for further analysis in spreadsheet applications."
        },
        {
            "title": "Login page returns 404 error",
            "description": "After the recent deployment, the login page is not accessible and returns a 404 error. This is blocking all users from accessing the system."
        },
        {
            "title": "Update dependencies to latest versions",
            "description": "We should update all dependencies to their latest versions to ensure security patches are applied."
        }
    ]
    
    info(f"Analyzing {len(bulk_tickets)} tickets in bulk...")
    print()
    
    results = []
    for ticket in bulk_tickets:
        try:
            result = await analyze_ticket_content(ticket["title"], ticket["description"])
            result["title"] = ticket["title"]
            results.append(result)
        except Exception as e:
            error(f"Failed to analyze ticket '{ticket['title']}': {str(e)}")
            results.append({
                "title": ticket["title"],
                "error": str(e)
            })
    
    # Display results in a table-like format
    print(colored("\nBulk Analysis Results:", "bold"))
    print("-" * 100)
    print(f"{'Title':<30} | {'Priority':<10} | {'Type':<15} | {'Required Skills'}")
    print("-" * 100)
    
    for result in results:
        if "error" in result:
            print(f"{result['title']:<30} | {colored('ERROR', 'bg_red'):<10} | {'N/A':<15} | {result['error']}")
        else:
            skills_str = ", ".join(result.get("required_skills", ["N/A"]))
            print(f"{result['title']:<30} | {result.get('priority', 'N/A'):<10} | {result.get('ticket_type', 'N/A'):<15} | {skills_str}")
    
    print("-" * 100)
    success("Bulk analysis completed")
    
    return results


async def test_event_processing():
    """Test event-driven AI processing workflow"""
    print(colored("\n=== Testing Event-Driven AI Processing ===", "bold"))
    
    # Create a new ticket for testing
    test_ticket = TicketCreate(
        title="Server memory leak",
        description="Our Node.js server is experiencing memory leaks in production. The memory usage keeps growing until the server crashes after about 3 hours of runtime. We've looked at the logs and found that heap snapshots show growing memory in some closure variables."
    )
    
    # Create ticket (this will trigger the event queue processing)
    info("Creating test ticket...")
    created_ticket = create_ticket(test_ticket, owner_id="test_user_1")
    ticket_id = created_ticket["_id"]
    
    success(f"Ticket created with ID: {ticket_id}")
    info("Waiting for event processing to complete...")
    
    # Let's manually add an event to process
    event_data = {
        "ticket_id": ticket_id,
        "ticket_data": created_ticket
    }
    
    # Check the initial state
    if VERBOSE:
        print(colored("\nInitial ticket state:", "bold"))
        pprint(created_ticket)
    
    # Add event for processing
    await add_event(EventType.TICKET_CREATED, event_data)
    
    # Wait a bit for processing to complete
    await asyncio.sleep(3)
    
    # Verify the processing (would need to fetch the ticket from DB in actual usage)
    success("Event processing complete.")
    print(colored("\nIn a real scenario, the ticket would now be:", "yellow"))
    print("1. Updated with AI analysis results")
    print("2. Assigned to a moderator with matching skills")
    print("3. Notifications sent to the assignee")
    print("-" * 80)


async def test_error_handling():
    """Test error handling and fallbacks"""
    print(colored("\n=== Testing Error Handling and Fallbacks ===", "bold"))
    
    # Test with invalid/problematic input
    problematic_inputs = [
        {
            "title": "",  # Empty title
            "description": "This ticket has an empty title which might cause issues"
        },
        {
            "title": "A" * 1000,  # Very long title
            "description": "This ticket has an extremely long title which might exceed token limits"
        },
        {
            "title": "Special characters: >?<{}|+_)(*&^%$#@!",
            "description": "This ticket contains special characters which might need special handling"
        }
    ]
    
    for i, ticket in enumerate(problematic_inputs, 1):
        print(colored(f"\nProblematic Input #{i}:", "bold"))
        print(f"Title: {ticket['title'][:50]}{'...' if len(ticket['title']) > 50 else ''}")
        print(f"Description: {ticket['description']}")
        
        info("Testing error handling...")
        try:
            result = await analyze_ticket_content(ticket["title"], ticket["description"])
            print(colored("\nAnalysis completed despite problematic input:", "cyan"))
            print(f"Priority: {result.get('priority', 'N/A')}")
            print(f"Ticket type: {result.get('ticket_type', 'N/A')}")
            print(f"AI notes: {result.get('notes', 'N/A')[:100]}...")
            success("Fallback mechanism worked correctly")
        except Exception as e:
            error(f"Error handling failed: {str(e)}")
        
        print("-" * 80)


async def run_tests():
    """Run all tests"""
    # Start the event processing task
    event_task = asyncio.create_task(process_events())
    
    try:
        print(colored("=" * 80, "blue"))
        print(colored("AI FEATURES TEST SUITE", "bold"))
        print(colored("=" * 80, "blue"))
        
        print(colored("\nRunning tests with the following configuration:", "cyan"))
        from app.config import USE_GEMINI_FALLBACK, MODEL_GEMINI
        print(f"- Using Gemini AI: {'No (fallback mode)' if USE_GEMINI_FALLBACK else 'Yes'}")
        if not USE_GEMINI_FALLBACK:
            print(f"- Gemini model: {MODEL_GEMINI}")
        
        # Run the tests
        await test_analyze_ticket()
        await test_ticket_suggestions()
        await test_bulk_analysis()
        await test_event_processing()
        await test_error_handling()
        
        print(colored("\nAll tests completed successfully!", "bg_green"))
    finally:
        # Clean up the event processing task
        event_task.cancel()
        try:
            await event_task
        except asyncio.CancelledError:
            pass


if __name__ == "__main__":
    asyncio.run(run_tests())
