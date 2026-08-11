import math
import re
from typing import List, Dict, Any, Tuple
from backend.app.infrastructure.embeddings.chunker import CodeChunk


class InMemoryVectorStore:

    def __init__(self):
        self.documents: Dict[str, CodeChunk] = {}
        self.vectors: Dict[str, List[float]] = {}
        self.token_index: Dict[str, Set[str]] = {}

    def _tokenize(self, text: str) -> List[str]:
        return [w.lower() for w in re.findall(r'[A-Za-z0-9_]+', text) if len(w) > 2]

    def _simple_text_vectorize(self, text: str, dim: int = 32) -> List[float]:
        vec = [0.0] * dim
        tokens = self._tokenize(text)
        for i, word in enumerate(tokens):
            val = sum(ord(c) for c in word)
            vec[i % dim] += float(val % 100)
        
        norm = math.sqrt(sum(x * x for x in vec))
        if norm > 0:
            vec = [x / norm for x in vec]
        return vec

    def add_chunk(self, chunk: CodeChunk, vector: List[float] | None = None):
        self.documents[chunk.chunk_id] = chunk
        if vector is None:
            vector = self._simple_text_vectorize(chunk.content)
        self.vectors[chunk.chunk_id] = vector

    def search(self, query: str, top_k: int = 5) -> List[Tuple[CodeChunk, float]]:
        query_vec = self._simple_text_vectorize(query)
        query_tokens = set(self._tokenize(query))
        results: List[Tuple[CodeChunk, float]] = []

        for chunk_id, doc in self.documents.items():
            doc_vec = self.vectors.get(chunk_id)
            if not doc_vec:
                continue

            # 1. Cosine similarity
            dot = sum(a * b for a, b in zip(query_vec, doc_vec))

            # 2. Token overlap bonus (Hybrid RAG)
            doc_tokens = set(self._tokenize(doc.content))
            overlap = len(query_tokens.intersection(doc_tokens))
            keyword_score = float(overlap) / (len(query_tokens) or 1)

            # Combined hybrid score
            hybrid_score = (0.6 * dot) + (0.4 * keyword_score)
            results.append((doc, hybrid_score))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]
