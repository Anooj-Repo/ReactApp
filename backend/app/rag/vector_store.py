import re
import math
import json
from typing import List, Dict, Any, Optional
from collections import Counter

class DocumentChunk:
    def __init__(self, chunk_id: str, content: str, metadata: Dict[str, Any]):
        self.chunk_id = chunk_id
        self.content = content
        self.metadata = metadata

class VectorStore:
    def __init__(self):
        self.chunks: List[DocumentChunk] = []
        self.vocab: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r'\w+', text.lower())

    def add_chunks(self, chunks: List[DocumentChunk]):
        """Ingest document chunks and build embedding index."""
        self.chunks.extend(chunks)
        self._rebuild_index()

    def _rebuild_index(self):
        doc_count = len(self.chunks)
        if doc_count == 0:
            return
        
        doc_freq = Counter()
        for chunk in self.chunks:
            words = set(self._tokenize(chunk.content))
            for w in words:
                doc_freq[w] += 1

        self.vocab = {word: i for i, word in enumerate(doc_freq.keys())}
        self.idf = {word: math.log((doc_count + 1) / (freq + 1)) + 1.0 for word, freq in doc_freq.items()}

    def _get_vector(self, text: str) -> Dict[str, float]:
        tokens = self._tokenize(text)
        counts = Counter(tokens)
        total = len(tokens) if tokens else 1
        
        vec = {}
        for word, count in counts.items():
            if word in self.idf:
                tf = count / total
                vec[word] = tf * self.idf[word]
        return vec

    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        intersection = set(vec1.keys()) & set(vec2.keys())
        dot_product = sum(vec1[w] * vec2[w] for w in intersection)
        
        norm1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
        norm2 = math.sqrt(sum(v ** 2 for v in vec2.values()))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot_product / (norm1 * norm2)

    def similarity_search(
        self,
        query: str,
        top_k: int = 3,
        doc_type_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search for top_k relevant document chunks matching query with optional doc_type filter."""
        query_vec = self._get_vector(query)
        results = []

        for chunk in self.chunks:
            # Apply metadata filtering if specified
            if doc_type_filter:
                chunk_type = str(chunk.metadata.get("doc_type", "")).lower()
                if chunk_type != doc_type_filter.lower():
                    continue

            chunk_vec = self._get_vector(chunk.content)
            score = self._cosine_similarity(query_vec, chunk_vec)
            
            if score > 0.0:
                results.append({
                    "chunk_id": chunk.chunk_id,
                    "score": round(score, 4),
                    "content": chunk.content,
                    "metadata": chunk.metadata
                })

        # Sort by similarity score descending
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

# Global VectorStore Singleton
vector_store = VectorStore()
