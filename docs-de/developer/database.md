# Datenbank & Migrationen

PaperSync nutzt SQLite über SQLAlchemy. Das Schema wird mit Alembic verwaltet; die Migrationen
liegen in `migrations/versions/` und laufen beim Start der Anwendung automatisch
(`alembic upgrade head` im Lifespan-Handler).

## Tabellen

| Tabelle | Inhalt |
| --- | --- |
| `settings` | Einstellungen aus der Weboberfläche, eine Zeile; API-Zugangsdaten verschlüsselt; `log_retention_days` (Standard 30, `0` behält alle Logs) |
| `processed_documents` | Eine Zeile pro synchronisiertem Dokument: Status, Versuchszähler, Paperless-IDs, Rechnungsdaten. Das ist die Dedup-Tabelle |
| `sync_state` | Letzter Sync, letzter erfolgreicher Sync, letzter Fehler, Gesamtzahl |
| `sync_logs` | Log-Einträge für die Weboberfläche; ältere als `log_retention_days` werden täglich gelöscht |

### Dokumentstatus

| Status | Bedeutung |
| --- | --- |
| `PENDING` | Nach Paperless-ngx hochgeladen, Ergebnis der Aufgabe noch unbekannt |
| `UPLOADED` | Paperless-Dokument-ID bekannt, erledigt |
| `FAILED` | Letzter Versuch fehlgeschlagen; `retry_count` zählt die Versuche. Ab `MAX_RETRIES` wird übersprungen |

## Eine Migration schreiben

1. Ändern Sie das Modell in `app/models/`.
2. Legen Sie die Revision an:

    ```bash
    alembic revision -m "kurze beschreibung"
    ```

    Nummerieren Sie wie die bestehenden (`004_…`) und setzen Sie `down_revision`.
3. SQLite kann die meisten Constraints nicht direkt ändern oder entfernen. Verwenden Sie den Batch-Modus:

    ```python
    with op.batch_alter_table("processed_documents", recreate="always") as batch:
        batch.add_column(...)
    ```

4. Implementieren Sie auch `downgrade()`.
5. Testen Sie gegen eine Datenbank, die **bereits Daten enthält**, nicht nur gegen eine leere:
   Upgrade, Zeilen prüfen, Downgrade, erneutes Upgrade. Ergänzen Sie einen Test in
   `tests/integration/test_migrations.py`.
