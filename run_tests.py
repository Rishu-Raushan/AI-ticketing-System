import sys
import subprocess
import time
import webbrowser
import os

def print_header(text):
    print("\n" + "=" * 50)
    print(f" {text} ".center(50, "="))
    print("=" * 50)

def run_command(command, background=False):
    print(f"Running: {command}")
    if background:
        if os.name == 'nt':  # Windows
            return subprocess.Popen(command, shell=True)
        else:  # Unix-like
            return subprocess.Popen(command, shell=True)
    else:
        subprocess.run(command, shell=True)
        return None

def main():
    print_header("AI Ticket System Test Suite")
    
    # Step 1: Check if servers are running
    print_header("Checking Servers")
    backend_running = False
    frontend_running = False
    
    # Check backend
    try:
        import requests
        response = requests.get("http://localhost:8000/docs")
        if response.status_code == 200:
            print("✓ FastAPI backend is running")
            backend_running = True
        else:
            print("✗ FastAPI backend returned unexpected status code:", response.status_code)
    except Exception as e:
        print("✗ FastAPI backend is not running:", str(e))
    
    # Check frontend
    try:
        response = requests.get("http://localhost:3001")
        if response.status_code == 200:
            print("✓ React frontend is running")
            frontend_running = True
        else:
            print("✗ React frontend returned unexpected status code:", response.status_code)
    except Exception as e:
        print("✗ React frontend is not running:", str(e))
    
    # Step 2: Start servers if not running
    processes = []
    
    if not backend_running:
        print_header("Starting Backend Server")
        backend_process = run_command("uvicorn app.main:app --reload", background=True)
        processes.append(backend_process)
        print("Waiting for backend to start...")
        time.sleep(5)
    
    if not frontend_running:
        print_header("Starting Frontend Server")
        frontend_process = run_command("cd frontend && npm start", background=True)
        processes.append(frontend_process)
        print("Waiting for frontend to start...")
        time.sleep(10)
    
    # Step 3: Run API tests
    print_header("Running API Tests")
    subprocess.run("python test_api_endpoints.py", shell=True)
    
    # Step 4: Open the login page in browser
    print_header("Opening Browser")
    print("Opening login page in browser...")
    webbrowser.open("http://localhost:3001")
    
    print_header("Instructions")
    print("1. Log in with your admin credentials")
    print("2. You should be redirected to the admin dashboard at /admin")
    print("3. If not redirected automatically, navigate manually to http://localhost:3001/admin")
    print("4. Press Ctrl+C in this terminal when done to stop the servers")
    
    # Keep servers running until user interrupts
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down servers...")
        for process in processes:
            process.terminate()
        print("Done!")

if __name__ == "__main__":
    main()
