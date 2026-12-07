import logging
from dataclasses import dataclass

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

logger = logging.getLogger("papersync.paperless")

# Paperless-ngx only accepts a window of recent API versions and answers
# anything older with "406 Not Acceptable". Version 9 is the oldest one
# current servers accept (9 and 10); it makes `created` a date field.
PAPERLESS_API_VERSION = 9


@dataclass
class PaperlessTag:
    id: int
    name: str


@dataclass
class PaperlessDocumentType:
    id: int
    name: str


@dataclass
class PaperlessCorrespondent:
    id: int
    name: str


class PaperlessService:
    def __init__(self, base_url: str, api_token: str) -> None:
        self._client = httpx.Client(
            base_url=base_url.rstrip("/"),
            headers={
                "Authorization": f"Token {api_token}",
                "Accept": f"application/json; version={PAPERLESS_API_VERSION}",
            },
            timeout=60,
        )

    def close(self) -> None:
        self._client.close()

    @retry(
        retry=retry_if_exception_type((httpx.NetworkError, httpx.TimeoutException)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=2, max=16),
        reraise=True,
    )
    def upload_document(
        self,
        pdf_bytes: bytes,
        filename: str,
        title: str | None = None,
        created: str | None = None,
        correspondent: int | None = None,
        document_type: int | None = None,
        tags: list[int] | None = None,
    ) -> str:
        """Upload PDF to Paperless. Returns the async task UUID."""
        files = {"document": (filename, pdf_bytes, "application/pdf")}
        data: dict[str, str | list[str]] = {}
        if title:
            data["title"] = title
        if created:
            data["created"] = created
        if correspondent:
            data["correspondent"] = str(correspondent)
        if document_type:
            data["document_type"] = str(document_type)
        if tags:
            # httpx sends a list value as one repeated multipart field per item
            data["tags"] = [str(tag_id) for tag_id in tags]

        response = self._client.post(
            "/api/documents/post_document/",
            files=files,
            data=data,
        )
        response.raise_for_status()
        task_uuid: str = response.json()
        logger.info("Uploaded %s to Paperless, task UUID: %s", filename, task_uuid)
        return task_uuid

    def get_task_status(self, task_uuid: str) -> dict:
        response = self._client.get("/api/tasks/", params={"task_id": task_uuid})
        response.raise_for_status()
        results = response.json()
        if isinstance(results, list) and results:
            return results[0]
        return {}

    def list_tags(self) -> list[PaperlessTag]:
        response = self._client.get("/api/tags/")
        response.raise_for_status()
        return [
            PaperlessTag(id=t["id"], name=t["name"]) for t in response.json().get("results", [])
        ]

    def list_document_types(self) -> list[PaperlessDocumentType]:
        response = self._client.get("/api/document_types/")
        response.raise_for_status()
        return [
            PaperlessDocumentType(id=t["id"], name=t["name"])
            for t in response.json().get("results", [])
        ]

    def list_correspondents(self) -> list[PaperlessCorrespondent]:
        response = self._client.get("/api/correspondents/")
        response.raise_for_status()
        return [
            PaperlessCorrespondent(id=t["id"], name=t["name"])
            for t in response.json().get("results", [])
        ]
