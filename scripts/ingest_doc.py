"""Build (or refresh) the FAISS index from the downloaded documentation.
Run after downloading the docs:   python scripts/ingest_docs.py          (add --force to rebuild everything)"""
import sys

from mmm_copilot.rag.index import build_index, get_embeddings
from mmm_copilot.utils.logger import get_logger

log = get_logger("ingest_docs")


def main() -> None:
    force = "--force" in sys.argv
    log.info("Loading the embedding model (the first run downloads it, about 130 MB) ...")
    stats = build_index(get_embeddings(), force=force)
    log.info("Done: %s", stats)


if __name__ == "__main__":
    main()