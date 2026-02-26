import pytest
import os
import json
from indexer.inverted_index import InvertedIndex

@pytest.fixture
def temp_index_path(tmp_path):
    return str(tmp_path / "test_index.json")

def test_index_add_document(temp_index_path):
    idx = InvertedIndex(storage_path=temp_index_path)
    idx.add_document("doc1", "http://test.com", "Test Title", "hello world hello")
    
    assert idx.total_docs == 1
    assert "hello" in idx.index
    assert idx.index["hello"]["doc1"] == 2
    assert idx.metadata["doc1"]["title"] == "Test Title"

def test_index_save_load(temp_index_path):
    idx = InvertedIndex(storage_path=temp_index_path)
    idx.add_document("doc1", "http://test.com", "Test Title", "hello world")
    
    # Create a new instance pointing to same file
    idx2 = InvertedIndex(storage_path=temp_index_path)
    assert idx2.total_docs == 1
    assert "hello" in idx2.index
    assert idx2.metadata["doc1"]["url"] == "http://test.com"

def test_index_search(temp_index_path):
    idx = InvertedIndex(storage_path=temp_index_path)
    idx.add_document("doc1", "http://test1.com", "Title 1", "python programming")
    idx.add_document("doc2", "http://test2.com", "Title 2", "java programming")
    idx.add_document("doc3", "http://test3.com", "Title 3", "python is a snake")
    
    results = idx.search("python")
    assert len(results) == 2
    # doc1 and doc3 contain python. 
    # TF-IDF: doc1 has python (tf=1), doc3 has python (tf=1).
    # Since they both have tf=1 and it's the only term, scores might be similar.
    assert results[0]["title"] in ["Title 1", "Title 3"]

def test_indexer_api(indexer_client, mocker):
    # Mock InvertedIndex.add_document to avoid disk I/O in API test if needed,
    # but here we use the actual class with default storage (which might be storage/index.json)
    # Better to mock the index instance inside indexer.main
    mock_index = mocker.patch("indexer.main.index")
    mock_index.search.return_value = [{"url": "http://test.com", "title": "Test", "score": 1.0}]
    
    response = indexer_client.get("/search", params={"q": "test"})
    assert response.status_code == 200
    assert response.json()["results"][0]["title"] == "Test"
