
# --------------------------------------------------
# Shared base
# --------------------------------------------------
FROM python:3.12-slim AS base

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libreoffice-calc \
    xvfb \
    fluxbox \
    x11vnc \
    novnc \
    websockify \
    chromium \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install --no-cache-dir uv

# Copy dependency metadata
COPY pyproject.toml uv.lock README.md ./

# Copy the application source
COPY src ./src


# --------------------------------------------------
# Runtime image: for GHCR distribution
# --------------------------------------------------
FROM base AS runtime

# Install only runtime dependencies
RUN uv sync --locked --no-dev

RUN uv run playwright install --with-deps chromium

ENV PATH="/app/.venv/bin:$PATH"

# Run the CLI directly
ENTRYPOINT ["dir2esse3"]


# --------------------------------------------------
# Development image: for VS Code Dev Container
# --------------------------------------------------
FROM base AS dev

RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    curl \
    && rm -rf /var/lib/apt/lists/*
    
# Install runtime and development dependencies
RUN uv sync --locked

RUN uv run playwright install --with-deps chromium

ENV PATH="/app/.venv/bin:$PATH"

# Dev Containers need to execute their own commands
ENTRYPOINT []

CMD ["bash"]
