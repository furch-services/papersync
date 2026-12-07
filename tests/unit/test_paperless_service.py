import os
from unittest.mock import MagicMock, patch

import httpx

os.environ.setdefault("SECRET_KEY", "20JYBYlqYwBOJcWMP7_7UC1ja3fPiJnXq10SEF09L6Q=")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from app.services.paperless import PAPERLESS_API_VERSION, PaperlessService  # noqa: E402


def _mock_response(json_data=None, status_code=200):
    resp = MagicMock(spec=httpx.Response)
    resp.status_code = status_code
    resp.raise_for_status = MagicMock()
    resp.json.return_value = json_data
    return resp


def test_client_requests_supported_api_version():
    svc = PaperlessService("https://paperless.example.com", "tok")
    accept = svc._client.headers["Accept"]
    svc.close()
    assert accept == f"application/json; version={PAPERLESS_API_VERSION}"
    assert PAPERLESS_API_VERSION >= 9


def test_upload_document_no_tags():
    mock_resp = _mock_response(json_data="uuid-abc")
    with patch.object(httpx.Client, "post", return_value=mock_resp):
        svc = PaperlessService("https://paperless.example.com", "tok")
        result = svc.upload_document(b"%PDF", "inv.pdf", title="Invoice 1")
        svc.close()
    assert result == "uuid-abc"


def test_upload_document_with_tags_posts_once():
    mock_resp = _mock_response(json_data="uuid-xyz")
    with patch.object(httpx.Client, "post", return_value=mock_resp) as mock_post:
        svc = PaperlessService("https://paperless.example.com", "tok")
        result = svc.upload_document(
            b"%PDF",
            "inv.pdf",
            title="Invoice 1",
            created="2026-12-01",
            correspondent=7,
            document_type=3,
            tags=[1, 2],
        )
        svc.close()
    assert result == "uuid-xyz"
    mock_post.assert_called_once()
    data = mock_post.call_args.kwargs["data"]
    assert data == {
        "title": "Invoice 1",
        "created": "2026-12-01",
        "correspondent": "7",
        "document_type": "3",
        "tags": ["1", "2"],
    }
    assert "document" in mock_post.call_args.kwargs["files"]


def test_upload_body_repeats_tag_field():
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json="uuid-body")

    svc = PaperlessService("https://paperless.example.com", "tok")
    svc._client._transport = httpx.MockTransport(handler)
    result = svc.upload_document(b"%PDF", "inv.pdf", tags=[5, 12])
    svc.close()
    assert result == "uuid-body"
    assert len(captured) == 1
    body = captured[0].read()
    assert body.count(b'name="tags"') == 2
    assert b"%PDF" in body
    assert captured[0].headers["Accept"].endswith(f"version={PAPERLESS_API_VERSION}")


def test_get_task_status_found():
    mock_resp = _mock_response(json_data=[{"status": "SUCCESS", "related_document": 42}])
    with patch.object(httpx.Client, "get", return_value=mock_resp):
        svc = PaperlessService("https://paperless.example.com", "tok")
        status = svc.get_task_status("some-uuid")
        svc.close()
    assert status["related_document"] == 42


def test_get_task_status_empty():
    mock_resp = _mock_response(json_data=[])
    with patch.object(httpx.Client, "get", return_value=mock_resp):
        svc = PaperlessService("https://paperless.example.com", "tok")
        status = svc.get_task_status("some-uuid")
        svc.close()
    assert status == {}


def test_list_tags():
    mock_resp = _mock_response(
        json_data={"results": [{"id": 1, "name": "Rechnung"}, {"id": 2, "name": "2024"}]}
    )
    with patch.object(httpx.Client, "get", return_value=mock_resp):
        svc = PaperlessService("https://paperless.example.com", "tok")
        tags = svc.list_tags()
        svc.close()
    assert len(tags) == 2
    assert tags[0].name == "Rechnung"


def test_list_document_types():
    mock_resp = _mock_response(json_data={"results": [{"id": 3, "name": "Invoice"}]})
    with patch.object(httpx.Client, "get", return_value=mock_resp):
        svc = PaperlessService("https://paperless.example.com", "tok")
        types = svc.list_document_types()
        svc.close()
    assert types[0].id == 3


def test_list_correspondents():
    mock_resp = _mock_response(json_data={"results": [{"id": 7, "name": "ACME GmbH"}]})
    with patch.object(httpx.Client, "get", return_value=mock_resp):
        svc = PaperlessService("https://paperless.example.com", "tok")
        correspondents = svc.list_correspondents()
        svc.close()
    assert correspondents[0].name == "ACME GmbH"
