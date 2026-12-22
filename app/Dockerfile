# --- Stage 1: Validation / Build ---
FROM python:3.12-slim AS builder
WORKDIR /build
COPY server.py .
RUN python -m py_compile server.py

# --- Stage 2: Minimal Hardened Runtime ---
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080 \
    APP_ENV=production

# Create dedicated non-root user & group
RUN groupadd -r appgroup && useradd -r -g appgroup -s /sbin/nologin appuser

WORKDIR /app
COPY --from=builder --chown=appuser:appgroup /build/server.py /app/server.py

USER appuser
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')" || exit 1

CMD ["python", "/app/server.py"]