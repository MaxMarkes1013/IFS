from __future__ import annotations
import json
from dataclasses import dataclass
from typing import Any, Mapping, Optional

import requests

from .config import settings
from .logger import get_logger

log = get_logger()


def _sanitize_headers(headers: Mapping[str, str]) -> dict[str, str]:
    redact = {name.lower() for name in settings.http_log_redact_headers}
    sanitized: dict[str, str] = {}
    for key, value in headers.items():
        sanitized[key] = "***REDACTED***" if key.lower() in redact else value
    return sanitized


def _truncate(value: str, max_len: int) -> str:
    max_len = max(max_len, 0)
    if len(value) <= max_len:
        return value
    visible = value[:max_len]
    hidden = len(value) - max_len
    if visible:
        return f"{visible}... [truncated {hidden} chars]"
    return f"[truncated {hidden} chars]"


def _format_body_for_log(content_type: str | None, text: str, json_data: Any | None) -> str:
    if json_data is not None:
        rendered = json.dumps(json_data, ensure_ascii=False)
    elif content_type and "json" in content_type.lower():
        rendered = text
    else:
        rendered = text
    return _truncate(rendered, settings.http_log_body_max_len)

@dataclass
class ApiResponse:
    status_code: int
    json: Any | None
    text: str
    headers: dict[str, str]
    elapsed_ms: int

class ApiClient:
    def __init__(self, base_url: str | None = None, timeout_s: float | None = None):
        self.base_url = (base_url or settings.base_url).rstrip("/")
        self.timeout_s = timeout_s or settings.timeout_s
        self.session = requests.Session()

    def request(self, method: str, path: str, json_body: Optional[dict] = None) -> ApiResponse:
        method_upper = method.upper()
        url = f"{self.base_url}{path}"
        request_headers = _sanitize_headers(dict(self.session.headers))

        log.info("HTTP REQUEST method=%s url=%s timeout_s=%s", method_upper, url, self.timeout_s)
        log.info("HTTP REQUEST headers=%s", request_headers)
        if json_body is not None:
            request_body = _truncate(json.dumps(json_body, ensure_ascii=False), settings.http_log_body_max_len)
            log.info("HTTP REQUEST body=%s", request_body)

        try:
            r = self.session.request(
                method=method_upper,
                url=url,
                json=json_body,
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            log.exception("HTTP ERROR method=%s url=%s error=%s", method_upper, url, exc)
            raise

        elapsed_ms = int(r.elapsed.total_seconds() * 1000)
        log.info(
            "HTTP RESPONSE method=%s url=%s status=%s elapsed_ms=%s",
            method_upper,
            url,
            r.status_code,
            elapsed_ms,
        )
        log.info("HTTP RESPONSE headers=%s", _sanitize_headers(dict(r.headers)))

        try:
            data = r.json()
        except Exception:
            data = None

        content_type = r.headers.get("Content-Type")
        response_body = _format_body_for_log(content_type, r.text, data)
        log.info("HTTP RESPONSE body=%s", response_body)

        return ApiResponse(
            status_code=r.status_code,
            json=data,
            text=r.text,
            headers=dict(r.headers),
            elapsed_ms=elapsed_ms,
        )

    def get(self, path: str) -> ApiResponse:
        return self.request("GET", path)

    def post(self, path: str, json_body: dict) -> ApiResponse:
        return self.request("POST", path, json_body=json_body)

    def put(self, path: str, json_body: dict) -> ApiResponse:
        return self.request("PUT", path, json_body=json_body)

    def delete(self, path: str) -> ApiResponse:
        return self.request("DELETE", path)
