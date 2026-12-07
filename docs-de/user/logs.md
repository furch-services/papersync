# Logs

**Logs** in der Seitenleiste zeigt alles, was PaperSync getan hat, neueste zuerst, 50 Einträge pro Seite.

- **Level-Filter**: nur Einträge mit `DEBUG`, `INFO`, `WARNING`, `ERROR` oder `CRITICAL` anzeigen
- **Suche**: Volltextsuche in den Log-Meldungen
- **Zurücksetzen**: alle Filter aufheben

Die Seitennavigation unter der Tabelle zeigt die erste und die letzte Seite sowie die Seiten
rund um die aktuelle.

Jeder Sync schreibt einen Eintrag `Sync started` und einen Eintrag
`Sync finished: uploaded=… skipped=… errors=…`. Fehlermeldungen nennen das Dokument und die
Ursache, z. B. einen fehlgeschlagenen PDF-Download oder einen abgelehnten Upload. Wird ein
Sync gestartet, während schon einer läuft, steht nur
`Sync skipped (…): another sync is already running` im Log.

Einträge, die älter als die unter **Einstellungen** eingestellte Aufbewahrung sind (Standard
30 Tage), werden automatisch gelöscht.
