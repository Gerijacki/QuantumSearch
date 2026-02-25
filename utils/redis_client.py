import redis
import json
import os

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_QUEUE_NAME = "crawl_tasks"

class RedisClient:
    def __init__(self):
        # We can use synchronous client for API and async for worker if needed, 
        # but let's stick to sync for simplicity in API and use a short timeout in worker.
        self.client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

    def enqueue_url(self, url: str):
        task = {"url": url, "retries": 0}
        self.client.lpush(REDIS_QUEUE_NAME, json.dumps(task))

    def dequeue_task(self, timeout=1):
        # Return none immediately if timeout is small and no data
        task_data = self.client.brpop(REDIS_QUEUE_NAME, timeout=timeout)
        if task_data:
            return json.loads(task_data[1])
        return None

    def get_queue_length(self):
        return self.client.llen(REDIS_QUEUE_NAME)
