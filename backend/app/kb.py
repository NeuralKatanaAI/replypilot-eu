"""Knowledge-base ingestion and search (Day 4).

Docs in, chunks stored, search returns the right policy with its source —
Day 5's RAG drafts will cite exactly these chunks, so every chunk keeps
its document title and language. Retrieval quality is decided here,
before any LLM sees a prompt.

Embeddings sit behind the ``Embedder`` protocol. The default
``HashEmbedder`` is a deterministic local fallback (bag-of-words hashing,
no API key) so dev and tests run offline; a hosted embedder (Cohere,
Gemini) can replace it later without touching ingestion or search.
Production storage is Postgres + pgvector; the in-memory store here keeps
the same chunk shape so the swap stays boring.
"""

import hashlib
import math
import re
from dataclasses import dataclass, field
from typing import Protocol


def chunk_text(text: str, max_chars: int = 800, overlap: int = 100) -> list[str]:
    """Split a document into overlapping chunks.

    Paragraph boundaries first; only oversized paragraphs are hard-split.
    The overlap keeps a policy sentence cut in half retrievable from
    either side of the cut.
    """
    if max_chars <= 0 or not 0 <= overlap < max_chars:
        raise ValueError("need max_chars > overlap >= 0")
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        pieces = (
            [paragraph[i : i + max_chars] for i in range(0, len(paragraph), max_chars - overlap)]
            if len(paragraph) > max_chars
            else [paragraph]
        )
        for piece in pieces:
            if not current:
                current = piece
            elif len(current) + 2 + len(piece) <= max_chars:
                current = f"{current}\n\n{piece}"
            else:
                chunks.append(current)
                tail = current[-overlap:] if overlap else ""
                current = f"{tail}\n\n{piece}" if tail else piece
    if current:
        chunks.append(current)
    return chunks


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]:
        ...


class HashEmbedder:
    """Deterministic bag-of-words hashing embedder (dev/test fallback)."""

    def __init__(self, dims: int = 384) -> None:
        self.dims = dims

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            vector = [0.0] * self.dims
            for token in re.findall(r"\w+", text.lower()):
                digest = hashlib.sha256(token.encode("utf-8")).digest()
                vector[int.from_bytes(digest[:4], "big") % self.dims] += 1.0
            norm = math.sqrt(sum(v * v for v in vector)) or 1.0
            vectors.append([v / norm for v in vector])
        return vectors


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


@dataclass
class KnowledgeChunk:
    source: str
    language: str  # "en" | "de"
    text: str
    embedding: list[float] = field(default_factory=list)


class KnowledgeBase:
    """In-memory chunk store with cosine search (pgvector in production)."""

    def __init__(self, embedder: Embedder | None = None) -> None:
        self.embedder = embedder or HashEmbedder()
        self.chunks: list[KnowledgeChunk] = []

    def ingest(self, title: str, language: str, text: str) -> int:
        pieces = chunk_text(text)
        for piece, embedding in zip(pieces, self.embedder.embed(pieces)):
            self.chunks.append(KnowledgeChunk(title, language, piece, embedding))
        return len(pieces)

    def search(self, query: str, k: int = 3) -> list[dict]:
        if not self.chunks or k <= 0:
            return []
        (query_vector,) = self.embedder.embed([query])
        ranked = sorted(
            self.chunks,
            key=lambda chunk: cosine(query_vector, chunk.embedding),
            reverse=True,
        )
        return [
            {
                "source": chunk.source,
                "language": chunk.language,
                "text": chunk.text,
                "score": round(cosine(query_vector, chunk.embedding), 4),
            }
            for chunk in ranked[:k]
        ]
