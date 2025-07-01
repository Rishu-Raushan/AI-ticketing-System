# Backend Dockerfile for FastAPI + MongoDB + React

# 1. Backend (FastAPI)
FROM python:3.9-slim AS backend
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY .env ./

# 2. Frontend (React)
FROM node:18 AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm install
COPY frontend ./
RUN npm run build

# 3. Final image
FROM python:3.9-slim
WORKDIR /app
COPY --from=backend /app /app
COPY --from=frontend /frontend/build /app/frontend_build

# Install Uvicorn for production
RUN pip install uvicorn[standard] gunicorn

# Expose FastAPI port
EXPOSE 8000

# Start FastAPI (serving API and static frontend)
CMD ["gunicorn", "-k", "uvicorn.workers.UvicornWorker", "app.main:app", "--bind", "0.0.0.0:8000"]
