from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("BASE_URL", "https://jsonplaceholder.typicode.com")
    timeout_s: float = float(os.getenv("HTTP_TIMEOUT_S", "10"))
    http_log_body_max_len: int = int(os.getenv("HTTP_LOG_BODY_MAX_LEN", "1000"))
    http_log_redact_headers: tuple[str, ...] = (
        "authorization",
        "cookie",
        "set-cookie",
        "x-api-key",
        "proxy-authorization",
    )

settings = Settings()
