"""All RAG settings in one place."""
from ..data.config import ROOT

KB_DIR = ROOT / "data" / "knowledge_base"          # downloaded documentation (markdown files)
RAG_DIR = ROOT / "artifacts" / "rag"               # everything we compute lives here
INDEX_DIR = RAG_DIR / "faiss_index"                # the saved FAISS index  (index.faiss + index.pkl + meta.json)
CACHE_DB = RAG_DIR / "embedding_cache.sqlite"      # every chunk's vector, so re-ingesting never re-embeds old text

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"                 # 384-dim, 512-token limit, strong for its size
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"      # reads (question, passage) pairs together

CHUNK_SIZE = 1000          # characters (about 250 tokens; keeps maths-heavy chunks under the 512-token limit)
CHUNK_OVERLAP = 150
MIN_CHUNK_CHARS = 25       # drop only true fragments ("TBD"); short glossary definitions must survive

FETCH_K = 10               # how many candidates FAISS fetches
TOP_N = 3                  # how many passages survive re-ranking
MIN_RERANK_SCORE = 0.05    # below this the passage is treated as "not relevant"; calibrate with scripts/rag_debug.py