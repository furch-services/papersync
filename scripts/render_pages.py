"""Render every page of the web UI to static HTML files for validation (vnu, Biome).

The Jinja templates themselves aren't complete HTML documents (layouts, partials,
template expressions), so HTML validators check the rendered output instead.

Usage: python scripts/render_pages.py <output-dir>
"""

import os
import sys
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from unittest.mock import patch

_tmp = tempfile.mkdtemp()
os.environ.setdefault("SECRET_KEY", "20JYBYlqYwBOJcWMP7_7UC1ja3fPiJnXq10SEF09L6Q=")
os.environ.setdefault("APP_PASSWORD", "render")
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/render.db"
os.environ["LOG_FILE"] = f"{_tmp}/render.log"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from app.core.auth import SESSION_COOKIE, create_session_token  # noqa: E402
from app.core.csrf import generate_csrf_token  # noqa: E402
from app.core.database import Base, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.processed_document import FAILED, UPLOADED, ProcessedDocument  # noqa: E402
from app.repositories import log_repo  # noqa: E402
from app.services.sync import SyncResult  # noqa: E402

PAGES = {
    "login.html": "/login",
    "dashboard.html": "/dashboard",
    "documents.html": "/documents",
    "documents-search.html": "/documents?search=RE",
    "logs.html": "/logs",
    "settings.html": "/settings",
}


@asynccontextmanager
async def _no_lifespan(_app):
    yield


def _seed() -> None:
    Base.metadata.create_all(bind=engine)
    with get_db() as db:
        for i in range(1, 60):
            db.add(
                ProcessedDocument(
                    papierkram_document_id=i,
                    invoice_no=f"RE-{i:04d}",
                    document_date="2026-12-01",
                    total_gross=119.0 * i,
                    status=FAILED if i % 10 == 0 else UPLOADED,
                    retry_count=3 if i % 10 == 0 else 0,
                    paperless_document_id=None if i % 10 == 0 else 1000 + i,
                )
            )
        for i in range(60):
            log_repo.write_log(
                db, "INFO", "sync", f"Sync finished: uploaded={i} skipped=0 errors=0"
            )


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    _seed()
    with (
        patch.object(app.router, "lifespan_context", _no_lifespan),
        TestClient(app) as client,
    ):
        anon = client.get(PAGES["login.html"])
        anon.raise_for_status()
        (out / "login.html").write_text(anon.text, encoding="utf-8")
        client.cookies.set(SESSION_COOKIE, create_session_token())
        for name, path in PAGES.items():
            if name == "login.html":
                continue
            response = client.get(path)
            response.raise_for_status()
            (out / name).write_text(response.text, encoding="utf-8")
        # Dry-run result page (full page variant, without HTMX)
        with patch("app.api.sync.SyncService") as service:
            service.return_value.run_sync.return_value = SyncResult(
                uploaded=3, skipped=5, errors=0, dry_run=True
            )
            response = client.post("/sync/test", data={"csrf_token": generate_csrf_token()})
            response.raise_for_status()
            (out / "dry-run.html").write_text(response.text, encoding="utf-8")
    print(f"Rendered {len(PAGES) + 1} pages to {out}")


if __name__ == "__main__":
    main()
