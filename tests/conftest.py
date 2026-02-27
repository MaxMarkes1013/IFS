import pytest
from base.http_client import ApiClient

@pytest.fixture(scope="session")
def api() -> ApiClient:
    return ApiClient()