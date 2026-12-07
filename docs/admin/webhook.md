# Webhook

External tools (n8n, Zapier, cron, shell scripts) can trigger a sync without the web UI.

## Enable

Set `WEBHOOK_SECRET` in `.env` and restart the container:

```env
WEBHOOK_SECRET=<python3 -c "import secrets; print(secrets.token_hex(32))">
```

## Use

```bash
# Sync
curl -X POST https://papersync.example.com/sync/trigger \
  -H "Authorization: Bearer <WEBHOOK_SECRET>"

# Dry run
curl -X POST "https://papersync.example.com/sync/trigger?dry_run=true" \
  -H "Authorization: Bearer <WEBHOOK_SECRET>"
```

| Status | Meaning |
| --- | --- |
| `202 Accepted` | Sync started in the background |
| `401 Unauthorized` | Token missing or wrong |
| `409 Conflict` | A sync is already running; nothing was started |
| `503 Service Unavailable` | `WEBHOOK_SECRET` isn't set |

The result of the sync shows up in the dashboard and logs.
