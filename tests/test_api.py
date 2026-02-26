import pytest
import os
from unittest.mock import MagicMock

def test_api_status(api_client, mock_redis):
    mock_redis.get_queue_length.return_value = 5
    response = api_client.get("/status")
    assert response.status_code == 200
    assert response.json() == {"status": "online", "queue_length": 5}

def test_api_status_offline(api_client, mock_redis):
    mock_redis.get_queue_length.side_effect = Exception("Redis connection failed")
    response = api_client.get("/status")
    assert response.status_code == 200
    assert response.json() == {"status": "offline", "queue_length": 0}

def test_api_crawl_success(api_client, mock_redis):
    response = api_client.post("/crawl", json={"url": "https://example.com"})
    assert response.status_code == 200
    assert response.json()["message"] == "Task queued"
    mock_redis.enqueue_url.assert_called_once_with("https://example.com/")

def test_api_crawl_invalid_url(api_client):
    response = api_client.post("/crawl", json={"url": "invalid-url"})
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_api_search_success(api_client, mocker):
    # Mock httpx response
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"results": [{"title": "Test", "url": "http://test.com", "score": 1.0}]}
    mock_resp.raise_for_status = MagicMock()
    
    # We need to mock the AsyncClient.get globally or specifically in api.main
    mock_get = mocker.patch("httpx.AsyncClient.get", return_value=mock_resp)
    
    response = api_client.get("/search", params={"q": "test"})
    assert response.status_code == 200
    assert response.json()["query"] == "test"
    assert len(response.json()["results"]) == 1
