# ── Stage 1: Build React app ──────────────────────────────────────────────────
FROM node:22-slim AS builder
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build


# ── Stage 2: Python base ──────────────────────────────────────────────────────
FROM python:3.12-slim AS base

# System dependencies required by WeasyPrint for PDF generation
RUN apt-get update && apt-get install -y --no-install-recommends \
    libcairo2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf-xlib-2.0-0 \
    libffi-dev \
    shared-mime-info \
    && rm -rf /var/lib/apt/lists/*

# Non-root user — UID 1000 matches typical WSL2 user to avoid volume permission issues
RUN useradd -m -u 1000 -s /bin/bash appuser


# ── Stage 3: Development ──────────────────────────────────────────────────────
FROM base AS development

# Dev tooling: git, curl (for Claude installer + nodesource), sudo (passwordless for dev convenience)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    sudo \
    && rm -rf /var/lib/apt/lists/* \
    && echo "appuser ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/appuser

# Install uv — fast Python package manager (replaces pip + venv)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

# Install Node.js 22 for Claude Code CLI
RUN curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
USER appuser
EXPOSE 8000
# Keep container alive so VS Code can run postCreateCommand (which installs deps and starts the server)
CMD ["sleep", "infinity"]


# ── Stage 4: Production ───────────────────────────────────────────────────────
FROM base AS production

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Install Python runtime dependencies via uv (--frozen ensures uv.lock is authoritative)
COPY backend/pyproject.toml backend/uv.lock ./backend/
RUN cd backend && uv sync --no-dev --frozen

# Copy application source and built React assets
COPY backend/ ./backend/
COPY --from=builder /build/dist ./static

RUN mkdir -p /data && chown appuser:appuser /data

USER appuser
EXPOSE 8000
CMD ["sh", "-c", "cd /app/backend && .venv/bin/alembic upgrade head && .venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2"]
