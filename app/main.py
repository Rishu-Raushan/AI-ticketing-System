from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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

@app.get("/")
def read_root():
    return {"message": "AI Ticket System Backend Running"}
