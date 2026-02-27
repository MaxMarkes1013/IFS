from __future__ import annotations

from datetime import timedelta

import pytest
import requests

from base.http_client import ApiClient, _sanitize_headers, _truncate


class _DummyResponse:
    def __init__(
        self,
        *,
        status_code: int = 200,
        headers: dict[str, str] | None = None,
        text: str = "",
        json_data=None,
        elapsed_s: float = 0.123,
    ):
        self.status_code = status_code
        self.headers = headers or {}
        self.text = text
        self._json_data = json_data
        self.elapsed = timedelta(seconds=elapsed_s)

    def json(self):
        if isinstance(self._json_data, Exception):
            raise self._json_data
        return self._json_data


def test_sanitize_headers_masks_sensitive_values():
    headers = {
        "Authorization": "Bearer secret",
        "X-Api-Key": "secret-key",
        "Content-Type": "application/json",
    }
    sanitized = _sanitize_headers(headers)

    assert sanitized["Authorization"] == "***REDACTED***"
    assert sanitized["X-Api-Key"] == "***REDACTED***"
    assert sanitized["Content-Type"] == "application/json"


def test_truncate_boundary_and_overflow():
    assert _truncate("abcd", 4) == "abcd"
    assert _truncate("abcdef", 4) == "abcd... [truncated 2 chars]"


def test_logs_request_and_response_details_with_redaction_and_truncation(caplog, monkeypatch):
    client = ApiClient(timeout_s=5)
    client.session.headers.update({"Authorization": "Bearer secret", "X-Trace": "trace-1"})

    long_json = {"payload": "x" * 1500}
    response = _DummyResponse(
        status_code=201,
        headers={"Set-Cookie": "session=super-secret", "Content-Type": "application/json"},
        text='{"ok": true}',
        json_data=long_json,
        elapsed_s=0.2,
    )

    def fake_request(**kwargs):
        assert kwargs["method"] == "POST"
        assert kwargs["url"].endswith("/posts")
        assert kwargs["timeout"] == 5
        return response

    monkeypatch.setattr(client.session, "request", fake_request)
    caplog.set_level("INFO")

    client.post("/posts", json_body=long_json)
    logs = caplog.text

    assert "HTTP REQUEST method=POST" in logs
    assert "HTTP REQUEST headers=" in logs
    assert "***REDACTED***" in logs
    assert "Bearer secret" not in logs
    assert "HTTP REQUEST body=" in logs
    assert "[truncated " in logs

    assert "HTTP RESPONSE method=POST" in logs
    assert "status=201" in logs
    assert "HTTP RESPONSE headers=" in logs
    assert "session=super-secret" not in logs
    assert "HTTP RESPONSE body=" in logs


def test_logs_text_body_when_response_is_not_json(caplog, monkeypatch):
    client = ApiClient()
    html = "<html>" + ("x" * 1200) + "</html>"
    response = _DummyResponse(
        status_code=200,
        headers={"Content-Type": "text/html"},
        text=html,
        json_data=ValueError("not json"),
    )

    monkeypatch.setattr(client.session, "request", lambda **kwargs: response)
    caplog.set_level("INFO")

    client.get("/page")

    logs = caplog.text
    assert "HTTP RESPONSE body=" in logs
    assert "<html>" in logs
    assert "[truncated " in logs


def test_logs_http_error_and_reraises(caplog, monkeypatch):
    client = ApiClient()

    def raise_timeout(**kwargs):
        raise requests.exceptions.Timeout("timed out")

    monkeypatch.setattr(client.session, "request", raise_timeout)
    caplog.set_level("INFO")

    with pytest.raises(requests.exceptions.Timeout):
        client.get("/timeout")

    assert "HTTP ERROR method=GET" in caplog.text
    assert "/timeout" in caplog.text
