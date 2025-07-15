from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from app.routes import user, ticket, auth, ai, notification, file, ws, skills
from app.services.ticket_service import process_events
import asyncio

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user.router)
app.include_router(ticket.router)
app.include_router(auth.router)
app.include_router(ai.router)
app.include_router(notification.router)
app.include_router(file.router)
app.include_router(ws.router)
app.include_router(skills.router)

# Background task startup and shutdown
@app.on_event("startup")
async def startup_event():
    try:
        # Start the background task for ticket event processing
        app.state.background_task = asyncio.create_task(process_events())
        print("Background ticket processing task started")
    except Exception as e:
        print(f"Error starting background task: {str(e)}")

@app.on_event("shutdown")
async def shutdown_event():
    # Cancel the background task if the app is shutting down
    if hasattr(app.state, "background_task"):
        app.state.background_task.cancel()
        try:
            await app.state.background_task
        except asyncio.CancelledError:
            pass
        except Exception as e:
            print(f"Error during task shutdown: {str(e)}")
        print("Background ticket processing task stopped")

@app.get("/", response_class=HTMLResponse)
def read_root():
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>RNTBCI AI Service Connect Portal</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                color: #f1f5f9;
            }
            
            .main-container {
                text-align: center;
                max-width: 900px;
                padding: 60px 40px;
                background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
                border-radius: 20px;
                border: 2px solid #475569;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
                margin: 20px;
            }
            
            .main-title {
                font-size: clamp(2rem, 5vw, 4rem);
                font-weight: 900;
                letter-spacing: 3px;
                background: linear-gradient(45deg, #60a5fa, #34d399, #fbbf24, #f472b6);
                background-size: 400% 400%;
                background-clip: text;
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                text-shadow: 0 4px 8px rgba(0, 0, 0, 0.5);
                margin-bottom: 20px;
                animation: gradientShift 3s ease-in-out infinite;
            }
            
            .subtitle {
                font-size: 1.4rem;
                color: #cbd5e1;
                font-weight: 500;
                margin-bottom: 40px;
                opacity: 0.9;
            }
            
            .status-info {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 30px;
                margin-top: 40px;
            }
            
            .status-card {
                background: rgba(30, 41, 59, 0.8);
                padding: 30px;
                border-radius: 15px;
                border: 1px solid #475569;
                box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
                transition: transform 0.3s ease, box-shadow 0.3s ease;
            }
            
            .status-card:hover {
                transform: translateY(-5px);
                box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4);
            }
            
            .status-title {
                font-size: 1.2rem;
                font-weight: 700;
                color: #60a5fa;
                margin-bottom: 10px;
            }
            
            .status-text {
                color: #e2e8f0;
                font-size: 1rem;
                line-height: 1.6;
            }
            
            .api-endpoints {
                background: rgba(15, 23, 42, 0.6);
                padding: 25px;
                border-radius: 15px;
                border-left: 5px solid #34d399;
                margin-top: 30px;
                text-align: left;
            }
            
            .endpoint-title {
                color: #34d399;
                font-weight: 700;
                font-size: 1.1rem;
                margin-bottom: 15px;
            }
            
            .endpoint-list {
                color: #cbd5e1;
                font-family: 'Courier New', monospace;
                font-size: 0.9rem;
                line-height: 1.8;
            }
            
            @keyframes gradientShift {
                0%, 100% {
                    background-position: 0% 50%;
                }
                50% {
                    background-position: 100% 50%;
                }
            }
            
            @media (max-width: 768px) {
                .main-container {
                    padding: 40px 20px;
                    margin: 10px;
                }
                
                .main-title {
                    letter-spacing: 2px;
                }
                
                .subtitle {
                    font-size: 1.1rem;
                }
            }
        </style>
    </head>
    <body>
        <div class="main-container">
            <h1 class="main-title">RNTBCI AI SERVICE CONNECT PORTAL</h1>
            <p class="subtitle">Intelligent Ticket Management System Backend</p>
            
            <div class="status-info">
                <div class="status-card">
                    <div class="status-title">🚀 Backend Status</div>
                    <div class="status-text">FastAPI server is running successfully and ready to handle requests.</div>
                </div>
                
                <div class="status-card">
                    <div class="status-title">🤖 AI Services</div>
                    <div class="status-text">Intelligent ticket processing and automatic assignment algorithms are active.</div>
                </div>
                
                <div class="status-card">
                    <div class="status-title">📊 Database</div>
                    <div class="status-text">MongoDB connection established with real-time data synchronization.</div>
                </div>
            </div>
            
            <div class="api-endpoints">
                <div class="endpoint-title">📡 Available API Endpoints</div>
                <div class="endpoint-list">
                    • POST /auth/login - User authentication<br>
                    • GET /tickets/ - Retrieve tickets<br>
                    • POST /tickets/ai-create - Create ticket with AI analysis<br>
                    • GET /users/me - Get current user info<br>
                    • GET /admin/ - Admin dashboard data<br>
                    • WebSocket /ws - Real-time notifications
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content
