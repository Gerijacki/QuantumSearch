import asyncio
import httpx
from utils.redis_client import RedisClient
from utils.parser import Parser
from utils.logging_config import get_logger
import os

logger = get_logger("Worker")
redis_client = RedisClient()

async def process_task(task):
    """
    Main worker logic:
    1. Fetches HTML content from URL.
    2. Cleans and extracts text.
    3. Sends processed data to the Indexer service.
    """
    url = task["url"]
    logger.info(f"Processing URL: {url}")
    
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        async with httpx.AsyncClient(timeout=10.0, headers=headers, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            parsed_data = Parser.clean_html(response.text)
            logger.info(f"Successfully parsed: {parsed_data['title']}")
            
            # Send to Indexer service
            indexer_url = os.getenv("INDEXER_URL", "http://localhost:8001/index")
            payload = {
                "url": url,
                "title": parsed_data["title"],
                "content": parsed_data["content"]
            }
            async with httpx.AsyncClient() as index_client:
                await index_client.post(indexer_url, json=payload)
                logger.info(f"Indexed: {url}")
            
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error processing {url}: {e.response.status_code}")
    except Exception as e:
        logger.error(f"Error processing {url}: {e}")

async def worker_loop():
    """
    Infinite loop that polls Redis for new crawl tasks.
    """
    logger.info("Worker started, waiting for tasks...")
    while True:
        task = redis_client.dequeue_task()
        if task:
            await process_task(task)
        else:
            await asyncio.sleep(0.1)

if __name__ == "__main__":
    asyncio.run(worker_loop())
