"""
AI Ticket System Server Launcher

This script activates the virtual environment (if needed) and starts the FastAPI server
with proper configuration.

Usage:
    python run_server.py
"""

import os
import sys
import subprocess
import platform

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

# Print header
print(f"{Colors.HEADER}{Colors.BOLD}AI TICKET SYSTEM - SERVER LAUNCHER{Colors.END}")
print("=" * 50)

# Get the project root directory (where this script is located)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
print(f"{Colors.BLUE}Project root: {PROJECT_ROOT}{Colors.END}")

# Check if we're in a virtual environment
in_venv = sys.prefix != sys.base_prefix
if not in_venv:
    print(f"{Colors.YELLOW}Not running in a virtual environment. Attempting to activate...{Colors.END}")
    
    # Determine the virtual environment path
    venv_dir = os.path.join(PROJECT_ROOT, "newenv")
    
    if not os.path.exists(venv_dir):
        print(f"{Colors.RED}Virtual environment not found at {venv_dir}{Colors.END}")
        print(f"{Colors.YELLOW}Please create a virtual environment first.{Colors.END}")
        sys.exit(1)
    
    # Print activation instructions
    print(f"{Colors.GREEN}Please activate the virtual environment before running this script:{Colors.END}")
    
    if platform.system() == "Windows":
        print(f"{Colors.BLUE}  {venv_dir}\\Scripts\\activate{Colors.END}")
    else:
        print(f"{Colors.BLUE}  source {venv_dir}/bin/activate{Colors.END}")
        
    print(f"{Colors.YELLOW}Then run this script again.{Colors.END}")
    sys.exit(0)

# Ensure we're in the project root directory
os.chdir(PROJECT_ROOT)
print(f"{Colors.GREEN}Working directory: {os.getcwd()}{Colors.END}")

# Check for .env file
if not os.path.exists(os.path.join(PROJECT_ROOT, '.env')):
    print(f"{Colors.YELLOW}Warning: .env file not found. Some features may not work properly.{Colors.END}")

# Start the FastAPI server
print(f"{Colors.GREEN}Starting FastAPI server...{Colors.END}")
print(f"{Colors.BLUE}Server will be available at http://127.0.0.1:8000{Colors.END}")
print(f"{Colors.BLUE}API documentation available at http://127.0.0.1:8000/docs{Colors.END}")
print(f"{Colors.YELLOW}Press CTRL+C to stop the server{Colors.END}")
print("=" * 50)

try:
    # Run uvicorn with the correct module path
    subprocess.run([sys.executable, "-m", "uvicorn", "app.main:app", "--reload"], check=True)
except KeyboardInterrupt:
    print(f"\n{Colors.YELLOW}Server stopped by user.{Colors.END}")
except subprocess.CalledProcessError as e:
    print(f"\n{Colors.RED}Error starting server: {e}{Colors.END}")
    sys.exit(1)
