import requests
import time
import webbrowser
import sys

# Wait for the server to start
print("Waiting for frontend server to start...")
time.sleep(5)

# List of URLs to check
urls = [
    "http://localhost:3001",         # Login page
    "http://localhost:3001/admin",   # Admin dashboard
    "http://localhost:3001/dashboard" # User dashboard
]

for url in urls:
    try:
        response = requests.head(url, timeout=5)
        if response.status_code < 400:
            print(f"✓ {url} is accessible (Status: {response.status_code})")
            
            # If the -o flag was passed, open the URL in the browser
            if len(sys.argv) > 1 and sys.argv[1] == "-o":
                print(f"Opening {url} in browser...")
                webbrowser.open(url)
                time.sleep(2)  # Give the browser time to open each URL
        else:
            print(f"✗ {url} returned status code {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"✗ {url} is not accessible: {e}")
        
print("\nInstructions:")
print("1. Go to http://localhost:3001 and log in with your admin credentials")
print("2. If the /users/me endpoint is working correctly, you should be automatically redirected to:")
print("   - http://localhost:3001/admin (if logged in as admin)")
print("   - http://localhost:3001/dashboard (if logged in as regular user)")
print("\nIf you're not redirected, check the browser console for errors.")
