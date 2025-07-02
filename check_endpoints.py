import requests

# List all available endpoints
url = "http://localhost:8000/openapi.json"
response = requests.get(url)

if response.status_code == 200:
    openapi = response.json()
    paths = openapi.get("paths", {})
    
    print("Available endpoints:")
    for path, methods in paths.items():
        for method in methods.keys():
            print(f"{method.upper()} {path}")
    
    # Look specifically for our status update endpoint
    status_endpoints = [path for path in paths.keys() if "status" in path]
    print(f"\nStatus-related endpoints: {status_endpoints}")
    
    # Check if our endpoint exists
    target_pattern = "/tickets/{ticket_id}/status"
    if target_pattern in paths:
        print(f"✅ Found our endpoint: {target_pattern}")
        methods = list(paths[target_pattern].keys())
        print(f"Available methods: {methods}")
    else:
        print(f"❌ Our endpoint not found: {target_pattern}")
        # Look for similar patterns
        ticket_endpoints = [path for path in paths.keys() if "tickets" in path and "{ticket_id}" in path]
        print(f"Similar ticket endpoints: {ticket_endpoints}")
else:
    print(f"Failed to get OpenAPI spec: {response.status_code}")
