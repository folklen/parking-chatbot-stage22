from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Iterable, List, Protocol

from app.guardrails import Guardrails

try:
    from langchain_community.docstore.in_memory import InMemoryDocstore
    from langchain_community.vectorstores import FAISS
except Exception:  # pragma: no cover
    FAISS = None
    InMemoryDocstore = None


class Retriever(Protocol):
    def similarity_search(self, query: str, k: int = 4) -> List[str]:
        ...


class LocalHashEmbeddings:
    """Deterministic lightweight embeddings that work without external APIs.

    They are not SOTA, but are good enough for a local Stage 1 demo and keep the
    project fully offline and easy to run on a student machine.
    """

    def __init__(self, dimension: int = 128):
        self.dimension = dimension

    def _tokenize(self, text: str) -> list[str]:
        return re.findall(r"[a-zA-Z0-9]+", text.lower())

    def _embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dimension
        for token in self._tokenize(text):
            index = hash(token) % self.dimension
            vector[index] += 1.0
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)

    def __call__(self, text: str) -> list[float]:
        return self.embed_query(text)


class InMemoryRetriever:
    def __init__(self, documents: List[str]):
        self.documents = documents

    def similarity_search(self, query: str, k: int = 4) -> List[str]:
        query_terms = set(query.lower().split())
        scored = []
        for document in self.documents:
            doc_terms = set(document.lower().split())
            score = len(query_terms.intersection(doc_terms))
            scored.append((score, document))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [doc for score, doc in scored[:k] if score > 0] or self.documents[:k]


class FAISSRetriever:
    def __init__(self, documents: list[str], index_path: str | None = None):
        if FAISS is None or InMemoryDocstore is None:
            raise RuntimeError(
                "FAISS dependencies are not installed. Run: pip install -r requirements.txt"
            )
        self.documents = documents
        self.embeddings = LocalHashEmbeddings()
        self.index_path = Path(index_path) if index_path else None
        self.vector_store = self._build_store(documents)

    def _build_store(self, documents: list[str]):
        vector_store = FAISS.from_texts(documents, self.embeddings)
        if self.index_path:
            self.index_path.mkdir(parents=True, exist_ok=True)
            vector_store.save_local(str(self.index_path))
        return vector_store

    def similarity_search(self, query: str, k: int = 4) -> list[str]:
        docs = self.vector_store.similarity_search(query, k=k)
        return [doc.page_content for doc in docs]


class KnowledgeBaseService:
    def __init__(self, retriever: Retriever, guardrails: Guardrails):
        self.retriever = retriever
        self.guardrails = guardrails

    def retrieve_safe_context(self, query: str, k: int = 4) -> List[str]:
        chunks = self.retriever.similarity_search(query, k=k)
        return self.guardrails.filter_context(chunks)


def chunk_markdown_file(path: str | Path) -> list[str]:
    text = Path(path).read_text(encoding="utf-8")
    blocks = [block.strip().replace("\n", " ") for block in text.split("\n\n")]
    return [block for block in blocks if block]
