"""
Cross-Encoder Reranker: Reranks retrieved documents using sentence-transformers
"""
from sentence_transformers import CrossEncoder
import os


class CrossEncoderReranker:
    """Cross-encoder reranker for improving retrieval quality"""

    def __init__(self, model_name="cross-encoder/ms-marco-MiniLM-L-6-v2"):
        """
        Initialize cross-encoder reranker

        Args:
            model_name: HuggingFace model name for cross-encoder
        """
        print(f"Loading cross-encoder model: {model_name}...")
        self.model = CrossEncoder(model_name)
        print("✓ Cross-encoder loaded")

    def rerank(self, query: str, documents: list[str], top_k: int = 4) -> list[dict]:
        """
        Score each document against the query using cross-encoder
        Returns top_k documents sorted by relevance score

        Args:
            query: User query string
            documents: List of document strings to rerank
            top_k: Number of top documents to return

        Returns:
            List of dicts with 'document' and 'score' keys, sorted by score
        """
        if not documents:
            return []

        # Create query-document pairs
        pairs = [[query, doc] for doc in documents]

        # Score all pairs
        scores = self.model.predict(pairs)

        # Combine documents with scores
        scored_docs = [
            {"document": doc, "score": float(score)}
            for doc, score in zip(documents, scores)
        ]

        # Sort by score descending, return top_k
        scored_docs.sort(key=lambda x: x["score"], reverse=True)
        return scored_docs[:top_k]

    def rerank_as_string(self, query: str, documents: list[str], top_k: int = 4) -> str:
        """
        Returns reranked documents as formatted string for LLM consumption

        Args:
            query: User query string
            documents: List of document strings to rerank
            top_k: Number of top documents to return

        Returns:
            Formatted string with reranked documents and scores
        """
        reranked = self.rerank(query, documents, top_k)
        if not reranked:
            return ""

        result = f"Top {len(reranked)} most relevant context chunks (reranked by relevance):\n\n"
        for i, item in enumerate(reranked, 1):
            result += f"[Chunk {i} - Relevance Score: {item['score']:.3f}]\n"
            result += item['document'] + "\n\n"
        return result
