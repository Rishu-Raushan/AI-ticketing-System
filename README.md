# AI Ticket System (FastAPI + MongoDB + React + Gemini)

## Overview

This project is a full-stack AI-powered ticketing system inspired by [hiteshchoudhary/AI-ticket-system](https://github.com/hiteshchoudhary/AI-ticket-system). It features a FastAPI backend with MongoDB, Gemini AI integration, real-time and email notifications, and a modern React frontend with dark mode.

---

## Features

- User registration, login, JWT authentication
- Role-based access (User/Admin/Moderator)
- Ticket creation, assignment, update, close
- Ticket comments/history
- File attachments for tickets
- In-app, email, and real-time (WebSocket) notifications
- Search and filter tickets by status, assignee, keyword, priority, skills, and ticket type
- Analytics dashboard for admins (open/closed stats, avg. resolution time)
- Gemini AI integration for:
  - Ticket analysis and classification
  - Priority assignment (low, medium, high, critical)
  - Skill requirements detection
  - AI-generated notes for ticket handling
  - Ticket type classification (bug, feature, question, support)
- Skill-based ticket assignment to moderators
- Event-driven architecture for async ticket processing
- Modern React frontend with dark mode toggle

---

## Advanced Features

### Moderator Role & Skill Management

- Create moderators with specific skills
- Update moderator skills via admin interface
- Assign moderator role to existing users
- Remove moderator privileges
- Skills-based ticket assignment system

### AI-Powered Ticket Processing

- Automated ticket analysis using Gemini AI
- Extraction of required skills from ticket content
- Priority level determination (low, medium, high, critical)
- Helpful notes generation for ticket handlers
- Ticket type classification
- Smart routing to moderators with matching skills

### Event-Driven Architecture

- Background processing of ticket events
- Asynchronous analysis and assignment
- Real-time notifications via WebSockets
- Email notifications for important events

---

## Project Structure

```
AI_ticket_v4/
│
├── app/                # FastAPI backend
│   ├── main.py         # FastAPI app entry
│   ├── core/           # Config, DB, security, email utils
│   ├── models/         # Data models (MongoDB style)
│   ├── routes/         # API routes (user, ticket, auth, ai, file, notification, ws)
│   ├── schemas/        # Pydantic schemas
│   ├── services/       # Business logic (ticket, user, gemini, etc.)
│
├── frontend/           # React frontend
│   ├── src/            # React source code
│   ├── public/         # Static files
│   ├── package.json    # Frontend dependencies
│
├── .env                # Environment variables (MongoDB, SMTP, Gemini, etc.)
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

---

## How to Run (Step-by-Step)

### 1. Clone the Repository

```sh
git clone <your-repo-url>
cd AI_ticket_v4
```

### 2. Configure Environment Variables

Edit `.env` with your MongoDB, SMTP, and Gemini API settings. Example:

```
MONGODB_URL=mongodb://localhost:27017/
MONGODB_DB=ai_ticket_db
SECRET_KEY=your-secret-key
GOOGLE_CREDENTIALS_PATH=path/to/your/google/credentials.json
PROJECT_ID=your-google-project-id
MODEL_GEMINI=gemini-pro
EMBEDDING_MODEL=textembedding-gecko
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your@gmail.com
UPLOAD_DIR=uploads
```

### 3. Set Up Python Environment & Install Backend Dependencies

```sh
python -m venv newenv
.\newenv\Scripts\activate
pip install -r requirements.txt
```

### 4. Start the FastAPI Backend

```sh
uvicorn app.main:app --reload
```

- API docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- WebSocket: `ws://localhost:8000/ws/notifications/{user_id}`

### 5. Set Up and Run the React Frontend

```sh
cd frontend
npm install
npm start
```

- Frontend: [http://localhost:3000](http://localhost:3000)

---

## API Endpoints

### Authentication

- `POST /auth/login`: User login
- `POST /users/register`: User registration

### User Management

- `GET /users/admin/list`: List all users (admin only)
- `POST /users/admin/{user_id}/activate`: Activate user
- `POST /users/admin/{user_id}/deactivate`: Deactivate user
- `POST /users/admin/{user_id}/promote`: Promote user to admin
- `POST /users/admin/{user_id}/demote`: Demote admin to regular user
- `POST /users/admin/create`: Create an admin user
- `POST /users/moderator/create`: Create a moderator
- `POST /users/admin/{user_id}/make-moderator`: Set user as moderator
- `POST /users/admin/{user_id}/remove-moderator`: Remove moderator role
- `POST /users/admin/{user_id}/update-skills`: Update moderator skills

### Ticket Management

- `POST /tickets/`: Create a new ticket
- `GET /tickets/`: Get user tickets
- `GET /tickets/admin/all`: Get all tickets (admin only)
- `POST /tickets/{ticket_id}/assign/{user_id}`: Assign ticket
- `PUT /tickets/{ticket_id}`: Update ticket
- `POST /tickets/{ticket_id}/close`: Close ticket
- `POST /tickets/{ticket_id}/comment`: Add comment to ticket
- `GET /tickets/{ticket_id}/comments`: Get ticket comments
- `GET /tickets/search`: Search tickets with filtering
- `GET /tickets/admin/stats`: Get ticket statistics
- `POST /tickets/ai-create`: Create and auto-assign ticket with AI

### AI Integration

- `POST /ai/suggest`: Get AI suggestion for ticket handling
- `POST /ai/analyze-ticket`: Analyze ticket content with AI

---

## Troubleshooting

### Google Vertex AI / Gemini API Issues

If you encounter errors like these when using Gemini AI features:
```
PermissionDenied: 403 Permission denied on resource project your-gcp-project-id. [reason: "CONSUMER_INVALID"
```

Try the following solutions:

1. **Verify Google Cloud Credentials:**
   - Make sure your service account JSON file is correct and has the right permissions
   - The service account needs the "Vertex AI User" role at minimum
   - Verify the file path in your `.env` is correct: `GOOGLE_CREDENTIALS_PATH=path/to/your/credentials.json`

2. **Enable Required APIs:**
   - Enable Vertex AI API in Google Cloud Console for your project
   - Enable Generative Language API (for Gemini models)

3. **Check Project ID:**
   - Verify your `PROJECT_ID` environment variable matches your Google Cloud project ID exactly

4. **API Quotas:**
   - Check if you've exceeded your API quotas or limits in Google Cloud Console

5. **Use Fallback Mode:**
   - For testing without Gemini API access, add to your `.env`:
   ```
   USE_GEMINI_FALLBACK=true
   ```
   - This will use mock implementations of the AI functions
   - Perfect for development and testing without API access

### MongoDB Connection Issues

If you see connection failures for MongoDB:

1. **Check Connection String:**
   - Verify your MongoDB connection string in `.env` is correct
   - For MongoDB Atlas, ensure your IP address is in the allowlist

2. **Database Permissions:**
   - Confirm the user has read/write permissions to the database

3. **Local Development:**
   - If using local MongoDB, make sure the service is running

### Email Notification Issues

If email notifications aren't working:

1. **SMTP Settings:**
   - Check your SMTP settings in `.env`
   - For Gmail, make sure you're using an App Password if 2FA is enabled

2. **Disable Email for Testing:**
   - You can comment out the email sending code in `app/core/email_utils.py` during development
