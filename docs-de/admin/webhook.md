# Webhook

Externe Werkzeuge (n8n, Zapier, Cron, Shell-Skripte) können einen Sync ohne Weboberfläche auslösen.

## Aktivieren

Setzen Sie `WEBHOOK_SECRET` in `.env` und starten Sie den Container neu:

```env
WEBHOOK_SECRET=<python3 -c "import secrets; print(secrets.token_hex(32))">
```

## Verwenden

```bash
# Sync
curl -X POST https://papersync.example.com/sync/trigger \
  -H "Authorization: Bearer <WEBHOOK_SECRET>"

# Testlauf
curl -X POST "https://papersync.example.com/sync/trigger?dry_run=true" \
  -H "Authorization: Bearer <WEBHOOK_SECRET>"
```

| Status | Bedeutung |
| --- | --- |
| `202 Accepted` | Sync im Hintergrund gestartet |
| `401 Unauthorized` | Token fehlt oder ist falsch |
| `409 Conflict` | Es läuft bereits ein Sync; es wurde nichts gestartet |
| `503 Service Unavailable` | `WEBHOOK_SECRET` ist nicht gesetzt |

Das Ergebnis des Syncs erscheint im Dashboard und in den Logs.
