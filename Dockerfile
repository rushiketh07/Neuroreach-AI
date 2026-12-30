# =============================================================================
# NeuroReach AI — Unified Full-Stack Production Dockerfile
# Builds React + Vite frontend and serves both UI and FastAPI API from one URL.
# =============================================================================

# Stage 1: Build Frontend
FROM node:22-alpine AS frontend-builder
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
# Empty VITE_API_BASE_URL makes the frontend use same-origin /api/* calls
ENV VITE_API_BASE_URL=""
RUN npm run build

# Stage 2: FastAPI Backend + Built Frontend
FROM python:3.12-slim
WORKDIR /app

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
COPY backend/schema.sql ./schema.sql
COPY --from=frontend-builder /build/frontend/dist ./frontend_dist

ENV FRONTEND_DIST_DIR=/app/frontend_dist
ENV PORT=8000
EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
