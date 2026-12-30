# --- Builder: install the API runtime requirements ---
FROM python:3.12-slim AS builder

ENV PIP_DEFAULT_TIMEOUT=120 PIP_RETRIES=10
WORKDIR /app

COPY services/api/requirements.txt ./
RUN --mount=type=cache,target=/root/.cache/pip pip install pip==25.2
RUN --mount=type=cache,target=/root/.cache/pip pip install --resume-retries 20 -r requirements.txt

# --- Runtime: slim image, non-root user ---
FROM python:3.12-slim AS runtime

RUN groupadd --system app && useradd --system --gid app app
WORKDIR /app

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY services/api/ .
COPY infra/scripts /app/infra/scripts
COPY db /app/db

RUN chown -R app:app /app
USER app

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["sh", "-c", "python /app/infra/scripts/migrate.py && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
