# Logs

**Logs** in der Seitenleiste zeigt alles, was PaperSync getan hat, neueste zuerst, 50 Einträge pro Seite.

- **Level-Filter**: nur Einträge mit `DEBUG`, `INFO`, `WARNING`, `ERROR` oder `CRITICAL` anzeigen
- **Suche**: Volltextsuche in den Log-Meldungen
- **Zurücksetzen**: alle Filter aufheben

Jeder Sync schreibt einen Eintrag `Sync started` und einen Eintrag
`Sync finished: uploaded=… skipped=… errors=…`. Fehlermeldungen nennen das Dokument und die
Ursache, z. B. einen fehlgeschlagenen PDF-Download oder einen abgelehnten Upload.
