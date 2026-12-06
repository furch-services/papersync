# Sicherheit

## Geheimnisse

- **`SECRET_KEY`** verschlüsselt die gespeicherten Zugangsdaten für Papierkram und Paperless
  (Fernet) und signiert Sitzungs-Cookies und CSRF-Tokens. Eine Änderung meldet alle ab und macht
  gespeicherte Zugangsdaten unlesbar; sie müssen dann neu eingegeben werden.
- **`APP_PASSWORD`** wird beim Start mit Argon2 gehasht und nie gespeichert.
- **`WEBHOOK_SECRET`** schützt den Webhook. Ohne ihn ist der Webhook deaktiviert.

Halten Sie `.env` aus der Versionsverwaltung heraus und nur für den Benutzer lesbar, der Docker ausführt.

## Authentifizierung

- Ein Benutzerkonto, festgelegt durch `APP_USERNAME` / `APP_PASSWORD`
- Signiertes Sitzungs-Cookie (`HttpOnly`, `SameSite=Lax`, in Produktion `Secure`), 8 Stunden gültig
- Abmelden widerruft die Sitzung. Widerrufe und Sitzungen überstehen keinen Neustart des Containers
- Ohne Sitzung leiten Seiten auf `/login` um, und `/api/*`-Endpunkte antworten mit `401`
- Formulare sind gegen CSRF geschützt

Ohne Anmeldung erreichbar: `/login`, `/health` und der Webhook `/sync/trigger` (der ein
eigenes Bearer-Token verwendet).

## Antwort-Header

Jede Antwort setzt `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` und
`Referrer-Policy: strict-origin-when-cross-origin`. CDN-Dateien (Bootstrap, HTMX, Chart.js)
werden mit Subresource-Integrity-Hashes geladen.

## Sicherheitslücken melden

Bitte folgen Sie der [Sicherheitsrichtlinie](https://github.com/furch-services/papersync/blob/main/SECURITY.md),
statt ein öffentliches Issue zu eröffnen.
