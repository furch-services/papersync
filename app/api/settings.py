from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.crypto import encrypt
from app.core.csrf import generate_csrf_token, verify_csrf_token
from app.core.database import get_db_session
from app.models.app_settings import MAX_LOG_RETENTION_DAYS
from app.repositories import log_repo, settings_repo
from app.scheduler import scheduler

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

DbSession = Annotated[Session, Depends(get_db_session)]


@router.get("/settings", response_class=HTMLResponse)
def settings_page(request: Request, db: DbSession) -> HTMLResponse:
    cfg = settings_repo.get_or_create_settings(db)
    return templates.TemplateResponse(
        request,
        "settings.html",
        {"cfg": cfg, "csrf_token": generate_csrf_token(), "error": None},
    )


@router.post("/settings", response_class=HTMLResponse)
def settings_save(
    request: Request,
    db: DbSession,
    csrf_token: Annotated[str, Form()],
    papierkram_api_url: Annotated[str, Form()],
    paperless_base_url: Annotated[str, Form()],
    papierkram_api_key: Annotated[str, Form()] = "",
    paperless_api_token: Annotated[str, Form()] = "",
    polling_interval_minutes: Annotated[int, Form()] = 5,
    default_tags: Annotated[str, Form()] = "",
    default_document_type: Annotated[str, Form()] = "",
    default_correspondent: Annotated[str, Form()] = "",
    log_retention_days: Annotated[int | None, Form()] = None,
) -> Response:
    if not verify_csrf_token(csrf_token):
        cfg = settings_repo.get_or_create_settings(db)
        return templates.TemplateResponse(
            request,
            "settings.html",
            {
                "cfg": cfg,
                "csrf_token": generate_csrf_token(),
                "error": "Invalid CSRF token — please reload and try again.",
            },
            status_code=403,
        )

    cfg = settings_repo.get_or_create_settings(db)
    cfg.papierkram_api_url = papierkram_api_url.strip()
    cfg.paperless_base_url = paperless_base_url.strip()
    cfg.polling_interval_minutes = max(1, polling_interval_minutes)
    cfg.default_tags = default_tags.strip() or None
    cfg.default_document_type = (
        int(default_document_type) if default_document_type.strip() else None
    )
    cfg.default_correspondent = (
        int(default_correspondent) if default_correspondent.strip() else None
    )

    if log_retention_days is not None:
        cfg.log_retention_days = min(max(0, log_retention_days), MAX_LOG_RETENTION_DAYS)

    if papierkram_api_key.strip():
        cfg.papierkram_api_key_encrypted = encrypt(papierkram_api_key.strip())
    if paperless_api_token.strip():
        cfg.paperless_api_token_encrypted = encrypt(paperless_api_token.strip())

    settings_repo.save_settings(db, cfg)
    scheduler.reschedule(cfg.polling_interval_minutes)
    # Apply a shorter retention right away instead of waiting for the daily job
    log_repo.delete_logs_older_than(db, cfg.log_retention_days)

    if request.headers.get("HX-Request"):
        return HTMLResponse(
            '<div class="alert alert-success alert-dismissible fade show" role="alert">'
            '<i class="bi bi-check-circle me-1" aria-hidden="true"></i> Einstellungen gespeichert.'
            '<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>'
        )
    return RedirectResponse("/settings?saved=1", status_code=303)
