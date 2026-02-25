from fastapi import FastAPI, Body
from indexer.inverted_index import InvertedIndex
import uuid
import os

# Create storage dir if not exists
os.makedirs("storage", exist_ok=True)

app = FastAPI(title="Indexer Service")
index = InvertedIndex(storage_path="storage/index.json")

@app.post("/index")
async def index_document(data: dict = Body(...)):
    doc_id = str(uuid.uuid4())
    index.add_document(
        doc_id=doc_id,
        url=data["url"],
        title=data["title"],
        text=data["content"]
    )
    return {"status": "indexed", "doc_id": doc_id}

@app.get("/search")
async def search(q: str):
    results = index.search(q)
    return {"results": results}

if __name__ == "__main__":
    import uvicorn
    # Create storage dir if not exists
    os.makedirs("storage", exist_ok=True)
    uvicorn.run(app, host="0.0.0.0", port=8001)
