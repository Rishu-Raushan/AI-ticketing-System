import os
import sys
from pymongo import MongoClient
from dotenv import load_dotenv

# Add some color to output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# Print header
print(f"{Colors.HEADER}{Colors.BOLD}AI TICKET SYSTEM - MONGODB CONNECTION TEST{Colors.END}")
print("=" * 50)

# Load environment variables
print(f"{Colors.BLUE}Loading environment variables...{Colors.END}")
load_dotenv()

# Get MongoDB connection details
MONGODB_URL = os.getenv("MONGODB_URL")
DB_NAME = os.getenv("MONGODB_DB", "ai_ticket_db_v1")

# Check if MongoDB URL is set
if not MONGODB_URL:
    print(f"{Colors.RED}[ERROR] MONGODB_URL environment variable is not set!{Colors.END}")
    print(f"{Colors.YELLOW}Please check your .env file and make sure MONGODB_URL is defined.{Colors.END}")
    sys.exit(1)

# Mask the password in the URL for display
masked_url = MONGODB_URL
if "@" in MONGODB_URL and "://" in MONGODB_URL:
    protocol_part = MONGODB_URL.split("://")[0]
    auth_part = MONGODB_URL.split("://")[1].split("@")[0]
    if ":" in auth_part:
        username = auth_part.split(":")[0]
        masked_url = f"{protocol_part}://{username}:******@{MONGODB_URL.split('@')[1]}"

print(f"{Colors.BLUE}[INFO] Using MongoDB connection:{Colors.END}")
print(f"  URL: {masked_url}")
print(f"  Database: {DB_NAME}")

try:
    # Connect to MongoDB
    print(f"{Colors.YELLOW}Attempting to connect to MongoDB...{Colors.END}")
    client = MongoClient(MONGODB_URL, serverSelectionTimeoutMS=5000)
    db = client[DB_NAME]
    
    # Test connection with ping
    client.admin.command('ping')
    print(f"{Colors.GREEN}[SUCCESS] Connected to MongoDB! Database: {DB_NAME}{Colors.END}")
    
    # List collections in the database
    collections = db.list_collection_names()
    print(f"{Colors.BLUE}[INFO] Database collections: {', '.join(collections) if collections else 'No collections found'}{Colors.END}")
    
    # Check for users and tickets collections
    users_count = db.users.count_documents({}) if "users" in collections else 0
    tickets_count = db.tickets.count_documents({}) if "tickets" in collections else 0
    
    print(f"{Colors.BLUE}[INFO] Collection counts:{Colors.END}")
    print(f"  Users: {users_count}")
    print(f"  Tickets: {tickets_count}")
    
except Exception as e:
    print(f"{Colors.RED}[ERROR] Could not connect to MongoDB: {e}{Colors.END}")
    print(f"{Colors.YELLOW}[HELP] Make sure your MongoDB server is running and the connection string is correct.{Colors.END}")
    sys.exit(1)

# Print startup instructions
print("\n" + "=" * 50)
print(f"{Colors.GREEN}{Colors.BOLD}CONNECTION SUCCESSFUL!{Colors.END}")
print(f"{Colors.YELLOW}{Colors.BOLD}STARTUP INSTRUCTIONS:{Colors.END}")
print(f"{Colors.BLUE}To start the FastAPI server, run this command from the project root directory:{Colors.END}")
print(f"{Colors.GREEN}cd {os.path.dirname(os.path.abspath(__file__))}{Colors.END}")
print(f"{Colors.GREEN}uvicorn app.main:app --reload{Colors.END}")
print("\n" + "=" * 50)
