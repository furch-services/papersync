import json
import logging
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.crypto import decrypt
from app.models.app_settings import AppSettings
from app.repositories import document_repo, log_repo, settings_repo, sync_state_repo
from app.services.paperless import PaperlessService
from app.sources.base import (
    DOCUMENT_TYPE_LABELS,
    INVOICE,
    DocumentSource,
    SourceDocument,
    document_label,
)
from app.sources.papierkram import PapierkramSource

logger = logging.getLogger("papersync.sync")


@dataclass
class SyncResult:
    uploaded: int
    skipped: int
    errors: int
    dry_run: bool


class SyncService:
    def __init__(self, db: Session) -> None:
        self._db = db

    def _build_clients(self) -> tuple[DocumentSource, PaperlessService] | None:
        cfg = settings_repo.get_settings(self._db)
        if not cfg or not cfg.papierkram_api_url or not cfg.paperless_base_url:
            log_repo.write_log(self._db, "ERROR", "sync", "Settings not configured — aborting sync")
            return None

        try:
            pk_key = decrypt(cfg.papierkram_api_key_encrypted) if cfg.papierkram_api_key_encrypted else ""
            pl_token = decrypt(cfg.paperless_api_token_encrypted) if cfg.paperless_api_token_encrypted else ""
        except ValueError as exc:
            log_repo.write_log(self._db, "ERROR", "sync", f"Failed to decrypt credentials: {exc}")
            return None

        source = PapierkramSource(cfg.papierkram_api_url, pk_key)
        return source, PaperlessService(cfg.paperless_base_url, pl_token)

    def _enabled_document_types(self, source: DocumentSource) -> list[str]:
        # Only invoices for now; per-type selection follows with multiple document types (#8)
        return [t for t in (INVOICE,) if t in source.supported_document_types()]

    def _fetch_documents(self, source: DocumentSource) -> list[SourceDocument] | None:
        documents: list[SourceDocument] = []
        for document_type in self._enabled_document_types(source):
            try:
                documents.extend(source.list_documents(document_type))
            except Exception as exc:
                msg = f"Failed to fetch {document_type} documents from {source.name}: {exc}"
                log_repo.write_log(self._db, "ERROR", source.name, msg)
                sync_state_repo.record_sync_error(self._db, msg)
                return None
        return documents

    def _upload_document(
        self,
        document: SourceDocument,
        source: DocumentSource,
        pl: PaperlessService,
        cfg: AppSettings | None,
    ) -> tuple[int, int]:
        """Returns (uploaded, errors) delta."""
        label = document_label(document)
        try:
            file = source.download(document)
        except Exception as exc:
            log_repo.write_log(
                self._db, "ERROR", source.name, f"Download failed for {label}: {exc}"
            )
            document_repo.mark_failed(self._db, document)
            return 0, 1

        tags = json.loads(cfg.default_tags) if cfg and cfg.default_tags else []
        type_label = DOCUMENT_TYPE_LABELS.get(document.document_type, document.document_type)
        title = document.title or f"{type_label} {document.document_no or document.external_id}"

        try:
            task_uuid = pl.upload_document(
                pdf_bytes=file.content,
                filename=file.filename,
                title=title,
                created=document.document_date,
                correspondent=cfg.default_correspondent if cfg else None,
                document_type=cfg.default_document_type if cfg else None,
                tags=tags,
            )
        except Exception as exc:
            log_repo.write_log(
                self._db, "ERROR", "paperless", f"Paperless upload failed for {label}: {exc}"
            )
            document_repo.mark_failed(self._db, document)
            return 0, 1

        document_repo.mark_processed(self._db, document, task_uuid=task_uuid)
        log_repo.write_log(self._db, "INFO", "sync", f"Uploaded {label} (task: {task_uuid})")
        return 1, 0

    def _finalize(self, uploaded: int, errors: int) -> None:
        if errors == 0:
            sync_state_repo.record_sync_success(self._db, uploaded)
        else:
            sync_state_repo.record_sync_error(self._db, f"Sync completed with {errors} error(s)")

    def run_sync(self, dry_run: bool = False) -> SyncResult:
        sync_state_repo.record_sync_start(self._db)
        log_repo.write_log(self._db, "INFO", "sync", f"Sync started (dry_run={dry_run})")

        clients = self._build_clients()
        if clients is None:
            return SyncResult(uploaded=0, skipped=0, errors=1, dry_run=dry_run)

        source, pl = clients
        documents = self._fetch_documents(source)
        if documents is None:
            source.close()
            pl.close()
            return SyncResult(uploaded=0, skipped=0, errors=1, dry_run=dry_run)

        cfg = settings_repo.get_settings(self._db)
        max_retries = settings.MAX_RETRIES
        uploaded = skipped = errors = 0

        for document in documents:
            label = document_label(document)
            if document_repo.is_processed(self._db, document):
                skipped += 1
                continue
            if document_repo.is_permanently_failed(self._db, document, max_retries):
                log_repo.write_log(self._db, "WARNING", "sync",
                    f"{label} permanently failed after {max_retries} attempts, skipping")
                skipped += 1
                continue
            if dry_run:
                log_repo.write_log(self._db, "INFO", "sync", f"[DRY RUN] Would upload {label}")
                uploaded += 1
                continue
            up, err = self._upload_document(document, source, pl, cfg)
            uploaded += up
            errors += err

        if not dry_run:
            self._resolve_pending_tasks(pl)

        source.close()
        pl.close()
        self._finalize(uploaded, errors)
        log_repo.write_log(self._db, "INFO", "sync",
            f"Sync finished: uploaded={uploaded} skipped={skipped} errors={errors}")
        return SyncResult(uploaded=uploaded, skipped=skipped, errors=errors, dry_run=dry_run)

    def _resolve_pending_tasks(self, pl: PaperlessService) -> None:
        pending = document_repo.get_pending_tasks(self._db)
        for doc in pending:
            try:
                status = pl.get_task_status(doc.paperless_task_uuid)
                result_id = status.get("related_document")
                if result_id:
                    document_repo.update_paperless_id(self._db, doc.id, result_id)
            except Exception as exc:
                logger.warning("Could not resolve task %s: %s", doc.paperless_task_uuid, exc)
