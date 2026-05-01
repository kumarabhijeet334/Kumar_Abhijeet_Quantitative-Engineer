"""PDF document retrieval service.

Extracts text from PDF files and performs keyword-based chunked retrieval.
In production, replace with a vector database (e.g. ChromaDB, Qdrant).
"""
import os
import re
from pathlib import Path
from typing import Optional
from functools import lru_cache

from pypdf import PdfReader
from loguru import logger

from app.core.config import get_settings


# ── document store ─────────────────────────────────────────────────────────

class DocumentChunk:
    def __init__(self, doc_name: str, page: int, chunk_idx: int, text: str):
        self.doc_name = doc_name
        self.page = page
        self.chunk_idx = chunk_idx
        self.text = text

    def __repr__(self):
        return f"<Chunk {self.doc_name} p{self.page}:{self.chunk_idx}>"


_chunk_store: list[DocumentChunk] = []
_loaded = False


def _chunk_text(text: str, chunk_size: int = 400, overlap: int = 80) -> list[str]:
    """Split text into overlapping chunks."""
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks


def load_pdfs(pdf_dir: Optional[str] = None) -> int:
    global _chunk_store, _loaded
    if _loaded:
        return len(_chunk_store)

    settings = get_settings()
    pdf_dir = pdf_dir or settings.pdf_data_dir
    pdf_path = Path(pdf_dir)

    if not pdf_path.exists():
        logger.warning(f"PDF dir not found: {pdf_path}")
        return 0

    _chunk_store = []
    for pdf_file in pdf_path.glob("*.pdf"):
        try:
            reader = PdfReader(str(pdf_file))
            doc_name = pdf_file.stem.replace("_", " ").title()
            for page_num, page in enumerate(reader.pages):
                page_text = page.extract_text() or ""
                page_text = re.sub(r'\s+', ' ', page_text).strip()
                if not page_text:
                    continue
                for chunk_idx, chunk in enumerate(_chunk_text(page_text)):
                    _chunk_store.append(DocumentChunk(doc_name, page_num + 1, chunk_idx, chunk))
            logger.info(f"Loaded PDF: {pdf_file.name}")
        except Exception as e:
            logger.error(f"Failed to load {pdf_file.name}: {e}")

    _loaded = True
    logger.info(f"PDF store ready: {len(_chunk_store)} chunks from {pdf_path}")
    return len(_chunk_store)


def search_documents(query: str, top_k: int = 5) -> list[dict]:
    """Simple TF-style keyword search over chunks."""
    if not _loaded:
        load_pdfs()

    query_terms = set(re.sub(r'[^\w\s]', '', query.lower()).split())
    if not query_terms:
        return []

    scored: list[tuple[float, DocumentChunk]] = []
    for chunk in _chunk_store:
        chunk_lower = chunk.text.lower()
        score = sum(1.0 + chunk_lower.count(term) * 0.5 for term in query_terms
                    if term in chunk_lower)
        if score > 0:
            scored.append((score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    results = []
    seen_texts: set[str] = set()

    for score, chunk in scored[:top_k * 2]:
        snippet = chunk.text[:300]
        if snippet in seen_texts:
            continue
        seen_texts.add(snippet)
        results.append({
            "source": chunk.doc_name,
            "page": chunk.page,
            "relevance_score": round(score, 2),
            "excerpt": chunk.text[:400] + ("…" if len(chunk.text) > 400 else ""),
        })
        if len(results) >= top_k:
            break

    logger.debug(f"PDF search for '{query}': {len(results)} results")
    return results


def list_documents() -> list[dict]:
    """List available documents."""
    if not _loaded:
        load_pdfs()

    docs: dict[str, int] = {}
    for chunk in _chunk_store:
        docs[chunk.doc_name] = docs.get(chunk.doc_name, 0) + 1

    return [{"name": name, "chunks": count} for name, count in docs.items()]
