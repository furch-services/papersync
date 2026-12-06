# Security

## Secrets

- **`SECRET_KEY`** encrypts the stored Papierkram and Paperless credentials (Fernet) and
  signs session cookies and CSRF tokens. Changing it logs everyone out and makes stored
  credentials unreadable, so they must be entered again.
- **`APP_PASSWORD`** is hashed with Argon2 when the app starts; it's never stored.
- **`WEBHOOK_SECRET`** protects the webhook. Without it the webhook is disabled.

Keep `.env` out of version control and readable only by the user running Docker.

## Authentication

- One user account, defined by `APP_USERNAME` / `APP_PASSWORD`
- Signed session cookie (`HttpOnly`, `SameSite=Lax`, `Secure` in production), valid for 8 hours
- Logout revokes the session. Revocations and sessions don't survive a container restart
- Without a session, pages redirect to `/login` and `/api/*` endpoints return `401`
- Forms are protected against CSRF

Exempt from login: `/login`, `/health` and the webhook `/sync/trigger` (which uses its
own bearer token).

## Response headers

Every response sets `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` and
`Referrer-Policy: strict-origin-when-cross-origin`. CDN assets (Bootstrap, HTMX,
Chart.js) are loaded with Subresource Integrity hashes.

## Reporting vulnerabilities

Please follow the [security policy](https://github.com/furch-services/papersync/blob/main/SECURITY.md)
instead of opening a public issue.
