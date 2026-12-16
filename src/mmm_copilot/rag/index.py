"""Build, save and load the FAISS index.  Vectors are stored in TWO places so we never re-embed needlessly:
  1. the FAISS index folder (what the app loads at runtime)
  2. a SQLite cache of every chunk's vector (so rebuilding after a small doc change embeds only the new chunks)"""
import hashlib
import json
import sqlite3
import time
from pathlib import Path

import numpy as np
from langchain_core.embeddings import Embeddings

from ..utils.logger import get_logger
from .chunking import split_documents
from .loader import load_documents
from .settings import (CACHE_DB, CHUNK_OVERLAP, CHUNK_SIZE, EMBEDDING_MODEL, INDEX_DIR, KB_DIR,
                       MIN_CHUNK_CHARS)

log = get_logger(__name__)


def get_embeddings(model_name: str = EMBEDDING_MODEL) -> Embeddings:
    """The real sentence-transformers model (downloaded once, then cached by Hugging Face)."""
    from langchain_huggingface import HuggingFaceEmbeddings
    return HuggingFaceEmbeddings(model_name=model_name, encode_kwargs={"normalize_embeddings": True})


class EmbeddingCache(Embeddings):
    """Wraps any embedder; remembers each text's vector in SQLite, keyed by (model name, hash of the text)."""

    def __init__(self, base: Embeddings, db_path, namespace: str):
        self.base, self.namespace, self.hits, self.misses = base, namespace, 0, 0
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(db_path))
        self.db.execute("CREATE TABLE IF NOT EXISTS vectors (key TEXT PRIMARY KEY, vec BLOB)")

    def _key(self, text: str) -> str:
        return hashlib.sha256(f"{self.namespace}\n{text}".encode("utf-8")).hexdigest()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        keys = [self._key(t) for t in texts]
        found = {}
        for i in range(0, len(keys), 500):                      # sqlite has a limit on query variables
            part = keys[i:i + 500]
            marks = ",".join("?" * len(part))
            found.update(dict(self.db.execute(f"SELECT key, vec FROM vectors WHERE key IN ({marks})", part)))
        missing = [i for i, k in enumerate(keys) if k not in found]
        self.hits += len(texts) - len(missing)
        self.misses += len(missing)
        if missing:                                             # embed only what we have not seen before
            new = self.base.embed_documents([texts[i] for i in missing])
            rows = [(keys[i], np.asarray(v, dtype="float32").tobytes()) for i, v in zip(missing, new)]
            self.db.executemany("INSERT OR REPLACE INTO vectors VALUES (?, ?)", rows)
            self.db.commit()
            found.update(dict(rows))
        return [np.frombuffer(found[k], dtype="float32").tolist() for k in keys]

    def embed_query(self, text: str) -> list[float]:
        return self.base.embed_query(text)

    def close(self) -> None:
        self.db.close()


def _faiss_class():
    """The one place that imports FAISS. langchain-community is being phased out by LangChain;
    when a maintained replacement exists, change only this function."""
    from langchain_community.vectorstores import FAISS
    return FAISS


def _fingerprint(docs, model_name: str) -> str:
    """Changes whenever the documents, the embedding model or the chunk settings change."""
    files = sorted((d.metadata["file"], hashlib.sha256(d.page_content.encode()).hexdigest()) for d in docs)
    payload = json.dumps({"model": model_name, "chunk": [CHUNK_SIZE, CHUNK_OVERLAP, MIN_CHUNK_CHARS],
                          "files": files})
    return hashlib.sha256(payload.encode()).hexdigest()


def build_index(embeddings: Embeddings, kb_dir=KB_DIR, index_dir=INDEX_DIR, cache_db=CACHE_DB,
                model_name: str = EMBEDDING_MODEL, force: bool = False) -> dict:
    """Embed the documents and save the FAISS index. Skips all work if nothing has changed."""
    FAISS = _faiss_class()
    index_dir = Path(index_dir)
    docs = load_documents(kb_dir)
    if not docs:
        raise FileNotFoundError(f"No markdown documents found under {kb_dir}. Run the download script first.")
    chunks = split_documents(docs)
    fp = _fingerprint(docs, model_name)

    meta_path = index_dir / "meta.json"
    if not force and meta_path.exists() and json.loads(meta_path.read_text()).get("fingerprint") == fp:
        log.info("Index is up to date (%d chunks); nothing to do.", len(chunks))
        return {"status": "up_to_date", "documents": len(docs), "chunks": len(chunks)}

    cached = EmbeddingCache(embeddings, cache_db, model_name)
    started = time.time()
    store = FAISS.from_documents(chunks, cached)
    index_dir.mkdir(parents=True, exist_ok=True)
    store.save_local(str(index_dir))
    stats = {"status": "built", "documents": len(docs), "chunks": len(chunks),
             "embedded_now": cached.misses, "reused_from_cache": cached.hits,
             "seconds": round(time.time() - started, 1)}
    cached.close()
    meta_path.write_text(json.dumps({**stats, "fingerprint": fp, "embedding_model": model_name,
                                     "built_at": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=2))
    log.info("Index built: %s", stats)
    return stats


def load_index(embeddings: Embeddings, index_dir=INDEX_DIR):
    """Load the saved FAISS index (fast: no embedding of documents happens here)."""
    FAISS = _faiss_class()
    index_dir = Path(index_dir)
    if not (index_dir / "index.faiss").exists():
        raise FileNotFoundError(f"RAG index not found at {index_dir}. Run: python scripts/ingest_docs.py")
    # FAISS stores its text/metadata with pickle, so only ever load an index that YOU built.
    return FAISS.load_local(str(index_dir), embeddings, allow_dangerous_deserialization=True)