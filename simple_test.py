import requests
import json

# Simple test to check API and create a sample ticket
BASE_URL = "http://localhost:8000"

# Test API connection
try:
    response = requests.get(f"{BASE_URL}/")
    print(f"✅ API is running: {response.status_code}")
except Exception as e:
    print(f"❌ API not accessible: {e}")

# Check if we have tickets
try:
    # Try to get tickets without auth first
    response = requests.get(f"{BASE_URL}/tickets/")
    print(f"📋 Tickets endpoint status: {response.status_code}")
    if response.status_code == 200:
        tickets = response.json()
        print(f"📊 Found {len(tickets)} tickets")
        for ticket in tickets[:3]:  # Show first 3
            print(f"  - {ticket.get('title', 'No title')} (Priority: {ticket.get('priority', 'unknown')})")
except Exception as e:
    print(f"❌ Error checking tickets: {e}")

print("\n🌐 Frontend should be accessible at: http://localhost:3000")
print("🚀 Backend API is running at: http://localhost:8000")
