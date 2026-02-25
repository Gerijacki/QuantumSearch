from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, HttpUrl
from utils.redis_client import RedisClient
from utils.logging_config import get_logger
import httpx
import os

# Metadata for Swagger
tags_metadata = [
    {"name": "Crawler", "description": "Endpoints para gestionar la indexación de páginas web."},
    {"name": "Buscador", "description": "Endpoints para realizar consultas en el índice invertido."},
    {"name": "Estado", "description": "Salud y estado del sistema distribuido."}
]

app = FastAPI(
    title="Quantum Search API",
    description="Motor de búsqueda distribuido con crawling paralelo y ranking TF-IDF.",
    version="1.0.0",
    openapi_tags=tags_metadata
)

# Mount static files
app.mount("/static", StaticFiles(directory="api/static"), name="static")

logger = get_logger("API")
redis_client = RedisClient()

class CrawlRequest(BaseModel):
    url: HttpUrl

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def read_root():
    with open("api/static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/crawl", tags=["Crawler"], summary="Encolar una URL para crawling")
async def crawl_url(request: CrawlRequest):
    """
    Recibe una URL y la inserta en la cola de Redis para que los workers la procesen.
    """
    logger.info(f"Received crawl request for: {request.url}")
    try:
        redis_client.enqueue_url(str(request.url))
        return {"message": "Task queued", "url": request.url}
    except Exception as e:
        logger.error(f"Error queueing URL: {e}")
        raise HTTPException(status_code=500, detail="Could not queue task")

@app.get("/search", tags=["Buscador"], summary="Buscar en el índice")
async def search(q: str = Query(..., min_length=1, description="Términos de búsqueda")):
    """
    Realiza una consulta al Indexer Service y devuelve los resultados ordenados por ranking TF-IDF.
    """
    logger.info(f"Search query received: {q}")
    base_indexer_url = os.getenv("INDEXER_URL", "http://localhost:8001")
    # Ensure it ends with /search
    indexer_url = f"{base_indexer_url.rstrip('/')}/search"
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(indexer_url, params={"q": q})
            response.raise_for_status()
            data = response.json()
            return {"query": q, "results": data["results"]}
        except Exception as e:
            logger.error(f"Error calling search: {e}")
            raise HTTPException(status_code=500, detail="Search engine unavailable")

@app.get("/status", tags=["Estado"], summary="Estado del sistema")
async def status():
    """
    Devuelve la longitud de la cola en Redis y el estado general.
    """
    try:
        q_len = redis_client.get_queue_length()
        return {
            "status": "online",
            "queue_length": q_len
        }
    except Exception:
        return {
            "status": "offline",
            "queue_length": 0
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

