# Installation

PaperSync ships as one Docker image: `ghcr.io/furch-services/papersync`.

## Image tags

| Tag | Content |
| --- | --- |
| `latest` | Newest release (recommended) |
| `X.Y.Z`, `X.Y` | A specific release, e.g. `1.1.0` |
| `edge` | Current state of the `main` branch: unreleased changes, may include database migrations |
| `sha-<commit>` | A specific build |

`latest` only changes when a new version is released. Pin `X.Y.Z` if you want to decide
yourself when to upgrade. Use `edge` only for testing.

## Docker Compose

The recommended setup runs PaperSync on an internal Docker network behind a reverse
proxy, **without publishing a port** on the host. See [Reverse proxy](reverse-proxy.md).

### 1. Create the shared network

```bash
docker network create internal
```

Your reverse proxy container must be attached to the same network.

### 2. Generate a secret key

```bash
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Keep this key safe. It encrypts the stored API credentials; if you lose it, you have to
enter the Papierkram and Paperless credentials again.

### 3. Create `.env`

```env
SECRET_KEY=<generated-key>
APP_USERNAME=admin
APP_PASSWORD=<a-strong-password>
```

All options are listed under [Configuration](configuration.md).

### 4. Create `docker-compose.yml`

```yaml
services:
  papersync:
    image: ghcr.io/furch-services/papersync:latest
    restart: unless-stopped
    env_file: .env
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    networks:
      - internal
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 15s

networks:
  internal:
    external: true
```

The app listens on port `8000` inside the network; the proxy reaches it at
`http://papersync:8000`.

!!! tip "Quick local test"
    To try PaperSync without a proxy, temporarily add `ports: ["8000:8000"]` and open
    `http://localhost:8000`. Set `APP_ENV=development` for plain HTTP, otherwise the
    browser won't send the session cookie. Don't run like this in production.

### 5. Start

```bash
docker compose up -d
```

On startup PaperSync applies database migrations, starts the scheduler and serves the
web UI. Then log in and enter the API credentials, see
[Getting started](../user/getting-started.md).

## Unraid

PaperSync is available in the Unraid **Community Applications** store.

1. In the Unraid web UI, open **Apps** and search for **PaperSync**.
2. Click **Install**, fill in `SECRET_KEY` and `APP_PASSWORD`, click **Apply**.

Data and logs are stored under `/mnt/user/appdata/papersync/`.

??? note "Manual template installation"
    Under **Docker → Add Container → Template repositories**, add
    `https://raw.githubusercontent.com/furch-services/papersync/main/unraid/papersync.xml`,
    save, then pick PaperSync from the template list.

With Nginx Proxy Manager or SWAG on Unraid, point a proxy host at
`http://papersync:8000` and keep `APP_ENV=production`.
