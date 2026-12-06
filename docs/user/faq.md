# FAQ

**An invoice is missing in Paperless-ngx. Why?**
PaperSync only syncs *sent* invoices (Papierkram states `unpaid`, `open`, `paid`,
`overdue`). Drafts are skipped. Check the invoice's status in Papierkram, then look for
it under **Dokumente** and in the **Logs**.

**Can I upload an invoice again?**
Not from the UI. PaperSync deliberately never uploads a document twice. Ask your
administrator if a re-upload is really needed.

**A document is "Endgültig fehlgeschlagen". What now?**
The logs show why each attempt failed. Once the cause is fixed (e.g. a wrong API token),
your administrator can reset the document so it's retried.

**Why do I have to log in again?**
Sessions last 8 hours and end when the container restarts.

**Does the dry run change anything?**
No. It only reads from Papierkram and shows what would be uploaded.
