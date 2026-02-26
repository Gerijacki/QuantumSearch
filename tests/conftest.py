import pytest
from fastapi.testclient import TestClient
from api.main import app
from indexer.main import app as indexer_app
from unittest.mock import MagicMock

@pytest.fixture
def api_client():
    return TestClient(app)

@pytest.fixture
def indexer_client():
    return TestClient(indexer_app)

@pytest.fixture
def mock_redis(mocker):
    mock = mocker.patch("api.main.redis_client")
    return mock

@pytest.fixture
def mock_httpx(mocker):
    mock = mocker.patch("httpx.AsyncClient.get")
    return mock
