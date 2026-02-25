from indexer.inverted_index import InvertedIndex

class SearchEngine:
    def __init__(self):
        self.index = InvertedIndex()

    def query(self, q: str):
        return self.index.search(q)
    
    def add_doc(self, doc_id, url, title, text):
        self.index.add_document(doc_id, url, title, text)
