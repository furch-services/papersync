# Betrieb

## Health-Check

`GET /health` braucht keine Anmeldung und liefert:

```json
{"status": "ok", "database": "ok", "last_sync_at": null, "last_sync_status": "never", "version": "1.1.7"}
```

Der Docker-Healthcheck im [Compose-Beispiel](installation.md#4-docker-composeyml-anlegen)
nutzt diesen Endpunkt.

## Logs

- In der Weboberfläche unter **Logs** (in der Datenbank gespeichert)
- Als Datei: `/app/logs/app.log` (eingebunden nach `./logs`), Rotation bei 10 MB, 5 Dateien werden aufbewahrt
- Auf der Standardausgabe des Containers: `docker compose logs -f papersync`

Setzen Sie vorübergehend `LOG_LEVEL=DEBUG` für mehr Details.

### Aufbewahrung der Logs

Log-Einträge in der Datenbank bleiben so viele Tage erhalten, wie unter **Einstellungen** →
**Logs aufbewahren (Tage)** eingestellt ist (Standard 30, `0` behält alle). Ältere Einträge
werden einmal täglich, beim Start und beim Speichern der Einstellungen gelöscht. Die Log-Datei
ist davon nicht betroffen; sie rotiert von selbst.

Alle Log-Einträge in der Datenbank einmalig löschen:

```bash
docker compose exec papersync python -c \
  "import sqlite3; c=sqlite3.connect('/app/data/papersync.db'); \
   n=c.execute('DELETE FROM sync_logs').rowcount; c.commit(); c.execute('VACUUM'); print(n, 'gelöscht')"
```

`VACUUM` verkleinert die Datenbankdatei. Meldet der Befehl `database is locked`, läuft gerade
ein Sync; versuchen Sie es kurz darauf erneut. Einstellungen und verarbeitete Dokumente bleiben
erhalten.

## Sicherung und Wiederherstellung

Alle dauerhaften Daten liegen in `./data/papersync.db`: Einstellungen (Zugangsdaten verschlüsselt),
die Liste der verarbeiteten Dokumente und die Logs.

```bash
# Sicherung (im laufenden Betrieb möglich)
docker compose exec papersync python -c \
  "import sqlite3; s=sqlite3.connect('/app/data/papersync.db'); d=sqlite3.connect('/app/data/backup.db'); s.backup(d)"
mv data/backup.db "papersync-$(date +%F).db"

# Wiederherstellung
docker compose stop papersync
cp papersync-JJJJ-MM-TT.db data/papersync.db
docker compose up -d
```

Sichern Sie auch `.env`. Ohne denselben `SECRET_KEY` lassen sich die gespeicherten Zugangsdaten
nicht entschlüsseln.

## Aktualisieren

```bash
docker compose pull
docker compose up -d
```

Datenbank-Migrationen laufen beim Start automatisch. Erstellen Sie vor dem Wechsel auf ein neues
Release eine Sicherung; ein Downgrade nach einer Migration braucht diese Sicherung.

## Endgültig fehlgeschlagenes Dokument erneut versuchen

Nach `MAX_RETRIES` fehlgeschlagenen Versuchen wird ein Dokument übersprungen. Sobald die Ursache
behoben ist, entfernen Sie den Eintrag, damit der nächste Sync es erneut versucht:

```bash
docker compose exec papersync python -c \
  "import sqlite3; c=sqlite3.connect('/app/data/papersync.db'); \
   c.execute(\"DELETE FROM processed_documents WHERE status='FAILED'\"); c.commit()"
```

Das setzt *alle* fehlgeschlagenen Dokumente zurück. Erfolgreich hochgeladene Dokumente sind nicht betroffen.
