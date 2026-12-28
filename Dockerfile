FROM ubuntu:24.04

# Update packages and install git, then clean up to keep the image small
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*



# First, build the application in the `/app` directory.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
WORKDIR /app


RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*


COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-cache --no-install-project

ADD . /app

COPY . .

RUN uv sync --frozen --no-cache



# Build static assets manifest for WhiteNoise CompressedManifestStaticFilesStorage.
RUN .venv/bin/python manage.py collectstatic --noinput 
# migrations
RUN .venv/bin/python manage.py makemigrations --noinput
RUN .venv/bin/python manage.py migrate --noinput

# Then, use a final image without uv
FROM python:3.12-slim-bookworm

# Copy the application from the builder
COPY --from=builder --chown=app:app /app /app

WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/app/.venv/bin:$PATH"

# Expose port 8000
EXPOSE 8000

# Use gunicorn on port 8000
CMD ["gunicorn", "--bind", ":8000", "--workers", "2", "config.wsgi"]
# Celery workers