import json
import math
import os
import threading

class InvertedIndex:
    """
    Core Search Engine logic implementing an Inverted Index with TF-IDF ranking.
    
    Attributes:
        storage_path (str): Path to the JSON file where the index is persisted.
        index (dict): The inverted index mapping words to document IDs and frequencies.
        metadata (dict): Mapping of document IDs to their metadata (URL, title, length).
        total_docs (int): Total number of documents indexed.
    """
    def __init__(self, storage_path="storage/index.json"):
        self.storage_path = storage_path
        self.index = {}  # word -> {doc_id: frequency}
        self.metadata = {}  # doc_id -> {url, title, length}
        self.total_docs = 0
        self.lock = threading.Lock()
        self.load()

    def add_document(self, doc_id, url, title, text):
        """
        Indexes a new document.
        
        Args:
            doc_id (str): Unique identifier for the document.
            url (str): The source URL.
            title (str): The document title.
            text (str): The cleaned text content of the document.
        """
        with self.lock:
            words = text.split()
            doc_len = len(words)
            self.metadata[doc_id] = {
                "url": url,
                "title": title,
                "length": doc_len
            }
            
            # Count word frequencies in this doc
            counts = {}
            for word in words:
                counts[word] = counts.get(word, 0) + 1
            
            # Update index
            for word, freq in counts.items():
                if word not in self.index:
                    self.index[word] = {}
                self.index[word][doc_id] = freq
            
            self.total_docs += 1
            self.save()

    def save(self):
        data = {
            "index": self.index,
            "metadata": self.metadata,
            "total_docs": self.total_docs
        }
        with open(self.storage_path, "w") as f:
            json.dump(data, f)

    def load(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r") as f:
                    data = json.load(f)
                    self.index = data.get("index", {})
                    self.metadata = data.get("metadata", {})
                    self.total_docs = data.get("total_docs", 0)
            except Exception:
                pass

    def search(self, query):
        """
        Performs a search over the index using TF-IDF ranking.
        
        Args:
            query (str): The search query string.
            
        Returns:
            list: A list of dicts containing ranked results (url, title, score).
        """
        if self.total_docs == 0:
            return []
        query_words = query.lower().split()
        scores = {}  # doc_id -> score
        
        for word in query_words:
            if word in self.index:
                # TF-IDF Calculation
                # TF (Term Frequency): raw count in this document
                # IDF (Inverse Document Frequency): log10(TotalDocs / DocsWithWord)
                docs_with_word = self.index[word]
                df = len(docs_with_word)
                idf = math.log10(self.total_docs / df) if df > 0 else 0
                
                for doc_id, tf in docs_with_word.items():
                    # Score is the sum of (TF * IDF) for each query term
                    score = tf * idf
                    scores[doc_id] = scores.get(doc_id, 0) + score
        
        # Sort by score descending
        ranked_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        results = []
        for doc_id, score in ranked_results:
            meta = self.metadata[doc_id]
            results.append({
                "url": meta["url"],
                "title": meta["title"],
                "score": score,
                "snippet": "" # For now empty
            })
            
        return results
