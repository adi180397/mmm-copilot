"""Two-stage retrieval: FAISS finds candidates fast, a cross-encoder re-ranks them accurately."""
from dataclasses import dataclass
from functools import lru_cache

from .settings import FETCH_K, MIN_RERANK_SCORE, RERANK_MODEL, TOP_N


@dataclass
class Passage:
    text: str
    title: str
    heading: str
    source: str
    score: float | None        # re-ranker score (None when no re-ranker is used)
    dense_rank: int            # position in the FAISS results before re-ranking (0 = best)


class CrossEncoderReranker:
    """Scores (question, passage) pairs jointly, which is slower but much more precise than comparing vectors."""

    def __init__(self, model_name: str = RERANK_MODEL, scorer=None):
        self.model_name, self._scorer, self._model = model_name, scorer, None   # scorer: test hook

    def score(self, query: str, texts: list[str]) -> list[float]:
        if self._scorer is not None:
            return [float(s) for s in self._scorer(query, texts)]
        if self._model is None:
            from sentence_transformers import CrossEncoder
            self._model = CrossEncoder(self.model_name)
        return [float(s) for s in self._model.predict([(query, t) for t in texts])]


class RagRetriever:
    def __init__(self, store, reranker: CrossEncoderReranker | None = None, fetch_k: int = FETCH_K,
                 top_n: int = TOP_N, min_score: float = MIN_RERANK_SCORE):
        self.store, self.reranker = store, reranker
        self.fetch_k, self.top_n, self.min_score = fetch_k, top_n, min_score

    def candidates(self, query: str):
        """Stage 1: the LangChain retriever over FAISS."""
        return self.store.as_retriever(search_kwargs={"k": self.fetch_k}).invoke(query)

    def retrieve(self, query: str) -> list[Passage]:
        docs = self.candidates(query)
        if not docs:
            return []
        if self.reranker is None:
            ranked = [(d, None, i) for i, d in enumerate(docs)][: self.top_n]
        else:                                                   # Stage 2: re-rank, drop weak matches, keep top_n
            scores = self.reranker.score(query, [d.page_content for d in docs])
            ranked = sorted(zip(docs, scores, range(len(docs))), key=lambda t: -t[1])
            ranked = [t for t in ranked if t[1] >= self.min_score][: self.top_n]
        return [Passage(text=d.page_content, title=d.metadata.get("title", ""), heading=d.metadata.get("heading", ""),
                        source=d.metadata.get("source", ""), score=s, dense_rank=i) for d, s, i in ranked]


@lru_cache(maxsize=1)
def load_default_retriever() -> RagRetriever:
    """The real thing: Hugging Face embeddings + saved FAISS index + cross-encoder. Built once per process."""
    from .index import get_embeddings, load_index
    return RagRetriever(load_index(get_embeddings()), CrossEncoderReranker())