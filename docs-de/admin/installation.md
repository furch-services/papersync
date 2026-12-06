# Installation

PaperSync wird als ein Docker-Image ausgeliefert: `ghcr.io/furch-services/papersync`.

## Image-Tags

| Tag | Inhalt |
| --- | --- |
| `latest` | Neuestes Release (empfohlen) |
| `X.Y.Z`, `X.Y` | Ein bestimmtes Release, z. B. `1.1.0` |
| `edge` | Aktueller Stand des Branches `main`: unveröffentlichte Änderungen, kann Datenbank-Migrationen enthalten |
| `sha-<commit>` | Ein bestimmter Build |

`latest` ändert sich nur, wenn eine neue Version erscheint. Pinnen Sie `X.Y.Z`, wenn Sie
selbst entscheiden möchten, wann Sie aktualisieren. Verwenden Sie `edge` nur zum Testen.

## Docker Compose

Empfohlen ist der Betrieb in einem internen Docker-Netzwerk hinter einem Reverse Proxy,
**ohne einen Port** auf dem Host freizugeben. Siehe [Reverse Proxy](reverse-proxy.md).

### 1. Gemeinsames Netzwerk anlegen

```bash
docker network create internal
```

Ihr Reverse-Proxy-Container muss im selben Netzwerk hängen.

### 2. Secret Key erzeugen

```bash
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Bewahren Sie diesen Schlüssel sicher auf. Er verschlüsselt die gespeicherten API-Zugangsdaten;
geht er verloren, müssen Sie die Zugangsdaten für Papierkram und Paperless neu eingeben.

### 3. `.env` anlegen

```env
SECRET_KEY=<erzeugter-schlüssel>
APP_USERNAME=admin
APP_PASSWORD=<ein-starkes-passwort>
```

Alle Optionen stehen unter [Konfiguration](configuration.md).

### 4. `docker-compose.yml` anlegen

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

Die Anwendung lauscht im Netzwerk auf Port `8000`; der Proxy erreicht sie unter
`http://papersync:8000`.

!!! tip "Schneller lokaler Test"
    Um PaperSync ohne Proxy auszuprobieren, ergänzen Sie vorübergehend `ports: ["8000:8000"]`
    und öffnen `http://localhost:8000`. Setzen Sie `APP_ENV=development` für reines HTTP,
    sonst schickt der Browser das Sitzungs-Cookie nicht mit. Nicht so produktiv betreiben.

### 5. Starten

```bash
docker compose up -d
```

Beim Start wendet PaperSync die Datenbank-Migrationen an, startet den Scheduler und stellt
die Weboberfläche bereit. Melden Sie sich dann an und tragen Sie die API-Zugangsdaten ein,
siehe [Erste Schritte](../user/getting-started.md).

## Unraid

PaperSync ist im Unraid-Store **Community Applications** verfügbar.

1. Öffnen Sie in der Unraid-Weboberfläche **Apps** und suchen Sie nach **PaperSync**.
2. Klicken Sie auf **Install**, füllen Sie `SECRET_KEY` und `APP_PASSWORD` aus und klicken Sie auf **Apply**.

Daten und Logs liegen unter `/mnt/user/appdata/papersync/`.

??? note "Template manuell installieren"
    Fügen Sie unter **Docker → Add Container → Template repositories**
    `https://raw.githubusercontent.com/furch-services/papersync/main/unraid/papersync.xml`
    hinzu, speichern Sie und wählen Sie PaperSync aus der Template-Liste.

Mit Nginx Proxy Manager oder SWAG auf Unraid richten Sie einen Proxy-Host auf
`http://papersync:8000` ein und lassen `APP_ENV=production`.
