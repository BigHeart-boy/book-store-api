FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml .
COPY uv.lock .
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*
RUN uv sync --locked --python 3.12
COPY . .

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "book_app.main:app", "--host", "0.0.0.0", "--port", "8000"]