import pytest
import json
from utils.redis_client import RedisClient

@pytest.fixture
def redis_client(mocker):
    # Mock the actual redis.Redis client
    mocker.patch("redis.Redis")
    return RedisClient()

def test_redis_enqueue(redis_client, mocker):
    mock_lpush = redis_client.client.lpush
    redis_client.enqueue_url("http://example.com")
    
    # Check if lpush was called with correct arguments
    args, kwargs = mock_lpush.call_args
    assert args[0] == "crawl_tasks"
    task = json.loads(args[1])
    assert task["url"] == "http://example.com"

def test_redis_dequeue(redis_client, mocker):
    mock_brpop = redis_client.client.brpop
    mock_brpop.return_value = ("crawl_tasks", json.dumps({"url": "http://test.com", "retries": 0}))
    
    task = redis_client.dequeue_task()
    assert task["url"] == "http://test.com"
    mock_brpop.assert_called_once_with("crawl_tasks", timeout=1)

def test_redis_get_length(redis_client, mocker):
    mock_llen = redis_client.client.llen
    mock_llen.return_value = 10
    
    assert redis_client.get_queue_length() == 10
    mock_llen.assert_called_once_with("crawl_tasks")
