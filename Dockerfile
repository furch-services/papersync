# Stage 1: Build dependencies
# Debian release pinned so the pinned apt package versions below stay installable
FROM python:3.13-slim-trixie AS builder

WORKDIR /build

COPY requirements.txt .

RUN pip install --prefix=/install --no-cache-dir --no-warn-script-location -r requirements.txt

# Stage 2: Runtime image
FROM python:3.13-slim-trixie AS runtime

LABEL org.opencontainers.image.title="PaperSync" \
      org.opencontainers.image.description="Synchronizes Papierkram invoices to Paperless-ngx"

RUN apt-get update && apt-get install -y --no-install-recommends gosu=1.17-* \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 1000 papersync \
    && useradd --uid 1000 --gid papersync --no-create-home --shell /usr/sbin/nologin papersync

WORKDIR /app

COPY --from=builder /install /usr/local
COPY app/ ./app/
COPY migrations/ ./migrations/
COPY alembic.ini .
COPY entrypoint.sh /entrypoint.sh

RUN chmod +x /entrypoint.sh \
    && mkdir -p /app/data /app/logs \
    && chown -R papersync:papersync /app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]

ENTRYPOINT ["/entrypoint.sh"]
