# syntax=docker/dockerfile:1.4
# ------------------------------------------------------------
# Build stage: compile the Next.js frontend
# ------------------------------------------------------------
FROM node:20-alpine AS frontend-builder
WORKDIR /app
# Copy only package files first for cache‑efficient install
COPY frontend/package*.json ./
RUN npm ci
# Copy the rest of the frontend source
COPY frontend/. ./
# Build the static site (output goes to /app/out)
RUN npm run build

# ------------------------------------------------------------
# Runtime stage: FastAPI backend
# ------------------------------------------------------------
FROM python:3.11-slim AS backend-runtime
# Install system dependencies needed for aiosqlite & uvicorn
RUN apt-get update && apt-get install -y --no-install-recommends \
        libsqlite3-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
# Copy backend requirements and install
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
# Copy backend source code
COPY backend/. ./
# Copy the built frontend from the previous stage
COPY --from=frontend-builder /app/out ./frontend/out
# Expose the default FastAPI port
EXPOSE 8000
# Environment variables (can be overridden at runtime)
ENV UVICORN_HOST=0.0.0.0
ENV UVICORN_PORT=8000
# Command to start the server
CMD ["sh", "-c", "uvicorn app.main:app --host ${UVICORN_HOST} --port ${UVICORN_PORT}"]
