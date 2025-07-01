#!/usr/bin/env python
"""
Frontend Debugger Tool

This script helps debug frontend route issues by:
1. Launching the frontend in a browser
2. Logging you in automatically
3. Attempting to access the admin dashboard
4. Providing browser debug instructions
"""

import requests
import json
import getpass
import webbrowser
import time
import sys
import os
import http.server
import socketserver
import threading

# API endpoints
BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3001"

def print_header(message):
    print("\n" + "=" * 50)
    print(f"  {message}")
    print("=" * 50)

def print_success(message):
    print(f"✅ SUCCESS: {message}")

def print_error(message):
    print(f"❌ ERROR: {message}")

def print_info(message):
    print(f"ℹ️ INFO: {message}")

def get_auth_token():
    print_header("Getting Authentication Token")
    
    username = input("Enter username: ")
    password = getpass.getpass("Enter password: ")
    
    data = {
        "username": username,
        "password": password
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login", 
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            token_data = response.json()
            print_success(f"Login successful")
            token = token_data.get("access_token")
            return token, username
        else:
            print_error(f"Login failed with status code {response.status_code}")
            print_error(f"Response: {response.text}")
            return None, username
    except Exception as e:
        print_error(f"Error during login: {str(e)}")
        return None, username

def create_debug_page(token, username):
    print_header("Creating Debug Page")
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Admin Dashboard Debug Tool</title>
        <style>
            body {{ 
                font-family: Arial, sans-serif; 
                margin: 0;
                padding: 20px;
                line-height: 1.6;
            }}
            .container {{ max-width: 800px; margin: 0 auto; }}
            .header {{ 
                background: #333; 
                color: white; 
                padding: 20px;
                border-radius: 5px;
                margin-bottom: 20px;
            }}
            .section {{
                border: 1px solid #ddd;
                padding: 15px;
                margin-bottom: 20px;
                border-radius: 5px;
            }}
            .button {{
                display: inline-block;
                background: #4CAF50;
                color: white;
                padding: 8px 16px;
                text-decoration: none;
                border-radius: 4px;
                margin: 5px;
            }}
            .button.red {{ background: #f44336; }}
            .code {{
                background: #f5f5f5;
                padding: 10px;
                border-left: 4px solid #ccc;
                margin: 10px 0;
                overflow: auto;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Admin Dashboard Debug Tool</h1>
                <p>This tool helps debug issues with accessing the admin dashboard.</p>
            </div>

            <div class="section">
                <h2>Authentication Information</h2>
                <p><strong>Username:</strong> {username}</p>
                <p><strong>Token:</strong> {token[:20]}...</p>
                
                <div class="code" id="tokenInfo">Loading token validation...</div>
            </div>

            <div class="section">
                <h2>Navigation Tests</h2>
                <a href="{FRONTEND_URL}" class="button" target="_blank">Open Login Page</a>
                <a href="{FRONTEND_URL}/dashboard" class="button" target="_blank">Open Dashboard</a>
                <a href="{FRONTEND_URL}/admin" class="button" target="_blank">Open Admin Dashboard</a>
            </div>

            <div class="section">
                <h2>Automatic Login</h2>
                <button id="autoLogin" class="button">Auto-Login & Try Admin</button>
                <div class="code" id="autoLoginResult">Results will appear here...</div>
            </div>

            <div class="section">
                <h2>Browser Console</h2>
                <p>Open your browser's developer tools (F12 or Ctrl+Shift+I) to check for:</p>
                <ul>
                    <li>JavaScript errors in the Console tab</li>
                    <li>Network requests to /users/me or other API endpoints</li>
                    <li>LocalStorage contents - check if token and user data exist</li>
                </ul>
                <button id="checkStorage" class="button">Check LocalStorage</button>
                <div class="code" id="storageResult">Results will appear here...</div>
            </div>

            <div class="section">
                <h2>Common Issues & Solutions</h2>
                <h3>Issue: Token not saved to localStorage</h3>
                <p>Solution: Manually set token with this button:</p>
                <button id="setToken" class="button">Save Token to LocalStorage</button>
                
                <h3>Issue: User object missing admin flag</h3>
                <p>Solution: Manually set user object with this button:</p>
                <button id="setAdminUser" class="button">Save Admin User to LocalStorage</button>
                
                <h3>Issue: CORS problems</h3>
                <p>Solution: Check for CORS errors in console and ensure backend has proper CORS headers</p>
            </div>
        </div>

        <script>
            // Validate token
            async function validateToken() {
                const token = "{token}";
                const tokenInfo = document.getElementById('tokenInfo');
                
                try {{
                    const response = await fetch("{BASE_URL}/users/me", {{
                        headers: {{
                            "Authorization": `Bearer ${token}`
                        }}
                    }});
                    
                    if (response.ok) {{
                        const userData = await response.json();
                        tokenInfo.innerHTML = `
                            <p><strong>Token is valid!</strong></p>
                            <p><strong>User data:</strong></p>
                            <pre>${JSON.stringify(userData, null, 2)}</pre>
                            <p><strong>Is Admin:</strong> ${{userData.is_admin ? "YES ✅" : "NO ❌"}}</p>
                        `;
                    }} else {{
                        tokenInfo.innerHTML = `
                            <p><strong>Token validation failed!</strong></p>
                            <p>Status: ${{response.status}}</p>
                            <p>Error: ${{await response.text()}}</p>
                        `;
                    }}
                }} catch (error) {{
                    tokenInfo.innerHTML = `
                        <p><strong>Error validating token:</strong></p>
                        <p>${{error.message}}</p>
                    `;
                }}
            }}
            
            // Auto login function
            document.getElementById('autoLogin').addEventListener('click', async () => {{
                const result = document.getElementById('autoLoginResult');
                result.innerHTML = "Attempting auto-login...";
                
                try {{
                    // First, clear any existing auth
                    localStorage.removeItem('token');
                    localStorage.removeItem('user');
                    
                    // Store token
                    localStorage.setItem('token', '{token}');
                    
                    // Get user info
                    const response = await fetch("{BASE_URL}/users/me", {{
                        headers: {{
                            "Authorization": `Bearer {token}`
                        }}
                    }});
                    
                    if (response.ok) {{
                        const userData = await response.json();
                        localStorage.setItem('user', JSON.stringify(userData));
                        
                        result.innerHTML = `
                            <p>Successfully stored authentication data!</p>
                            <p>Opening admin dashboard in 3 seconds...</p>
                        `;
                        
                        setTimeout(() => {{
                            window.open('{FRONTEND_URL}/admin', '_blank');
                        }}, 3000);
                    }} else {{
                        result.innerHTML = `
                            <p>Failed to get user data!</p>
                            <p>Status: ${{response.status}}</p>
                            <p>Error: ${{await response.text()}}</p>
                        `;
                    }}
                }} catch (error) {{
                    result.innerHTML = `Error: ${{error.message}}`;
                }}
            }});
            
            // Check localStorage
            document.getElementById('checkStorage').addEventListener('click', () => {{
                const result = document.getElementById('storageResult');
                const token = localStorage.getItem('token');
                const user = localStorage.getItem('user');
                
                result.innerHTML = `
                    <p><strong>token:</strong> ${{token ? token.substring(0, 20) + '...' : 'Not found'}}</p>
                    <p><strong>user:</strong> ${{user ? 'Found' : 'Not found'}}</p>
                    <pre>${{user ? JSON.stringify(JSON.parse(user), null, 2) : ''}}</pre>
                `;
            }});
            
            // Manually set token
            document.getElementById('setToken').addEventListener('click', () => {{
                localStorage.setItem('token', '{token}');
                alert('Token saved to localStorage!');
            }});
            
            // Manually set admin user
            document.getElementById('setAdminUser').addEventListener('click', async () => {{
                try {{
                    const response = await fetch("{BASE_URL}/users/me", {{
                        headers: {{
                            "Authorization": `Bearer {token}`
                        }}
                    }});
                    
                    if (response.ok) {{
                        const userData = await response.json();
                        // Ensure admin flag is set
                        userData.is_admin = true;
                        localStorage.setItem('user', JSON.stringify(userData));
                        alert('Admin user saved to localStorage!');
                    }} else {{
                        alert('Failed to get user data: ' + await response.text());
                    }}
                }} catch (error) {{
                    alert('Error: ' + error.message);
                }}
            }});
            
            // Run token validation on load
            validateToken();
        </script>
    </body>
    </html>
    """
    
    # Create debug directory if it doesn't exist
    if not os.path.exists("debug"):
        os.makedirs("debug")
    
    # Write the HTML file
    with open("debug/admin_debug.html", "w") as f:
        f.write(html_content)
    
    return os.path.abspath("debug/admin_debug.html")

def start_debug_server(html_path):
    port = 8888
    
    # Set up a simple HTTP server
    handler = http.server.SimpleHTTPRequestHandler
    
    # Get the directory of the HTML file
    os.chdir(os.path.dirname(os.path.dirname(html_path)))
    
    # Create the server
    httpd = socketserver.TCPServer(("", port), handler)
    
    print_info(f"Starting debug server at http://localhost:{port}/debug/admin_debug.html")
    
    # Start the server in a separate thread
    server_thread = threading.Thread(target=httpd.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    return f"http://localhost:{port}/debug/admin_debug.html"

def main():
    print_header("ADMIN DASHBOARD DEBUG TOOL")
    
    # Check if the backend is running
    try:
        requests.get(f"{BASE_URL}/docs")
        print_success("Backend server is running")
    except:
        print_error("Backend server is not running. Please start it first.")
        return
    
    # Check if the frontend is running
    try:
        requests.get(FRONTEND_URL)
        print_success("Frontend server is running")
    except:
        print_error("Frontend server is not running. Please start it first.")
        return
    
    # Get auth token
    token, username = get_auth_token()
    if not token:
        print_error("Cannot continue without a valid token")
        return
    
    # Create debug page
    html_path = create_debug_page(token, username)
    print_success(f"Debug page created at {html_path}")
    
    # Start debug server
    debug_url = start_debug_server(html_path)
    
    # Open the debug page in the default browser
    webbrowser.open(debug_url)
    
    print_header("DEBUG SERVER RUNNING")
    print_info("Debug page opened in your browser")
    print_info("Use the tools on the page to diagnose the admin dashboard issue")
    print_info("Press Ctrl+C to stop the debug server")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print_info("\nDebug server stopped")

if __name__ == "__main__":
    main()
