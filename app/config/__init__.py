# Config package

import os
from dotenv import load_dotenv
import secrets

# Load environment variables from .env file
print("[DEBUG] Loading environment variables...")
load_dotenv()

# MongoDB settings
MONGODB_URL = os.getenv("MONGODB_URL")
DATABASE_NAME = os.getenv("MONGODB_DB", "ai_ticket_db_v1")
print(f"[DEBUG] Environment loaded. MONGODB_URL: {MONGODB_URL}")

# JWT and security
SECRET_KEY = os.getenv("SECRET_KEY", secrets.token_urlsafe(32))
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# Google AI / Vertex AI settings
# Check both variable names for backward compatibility
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH") or os.getenv("GOOGLE_CREDENTIAL_PATH")
PROJECT_ID = os.getenv("PROJECT_ID")
MODEL_GEMINI = os.getenv("MODEL_GEMINI", "gemini-pro")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "textembedding-gecko@001")
REGION = os.getenv("REGION", "us-central1")
USE_GEMINI_FALLBACK = os.getenv("USE_GEMINI_FALLBACK", "false").lower() == "true"

print(f"Gemini AI settings:")
print(f"  - Credentials path: {GOOGLE_CREDENTIALS_PATH}")
print(f"  - Project ID: {PROJECT_ID}")
print(f"  - Model: {MODEL_GEMINI}")
print(f"  - Fallback mode: {'Enabled' if USE_GEMINI_FALLBACK else 'Disabled'}")

# Email settings
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)

# File uploads
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
# Create upload directory if it doesn't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
