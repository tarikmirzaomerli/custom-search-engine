from typing import Dict, List, Optional, Tuple
import numpy as np

from search_engine.semantic.embedder import SentenceEmbedder
from search_engine.semantic.store import VectorStore


class SemanticRetriever:
    """
    Semantic Retrieval Engine using Cosine Similarity over local VectorStore.
    
    Computes:
      cos_sim(q, d) = (q · d) / (||q|| * ||d||)
    Returns candidate document similarity scores.
    """

    def __init__(
        self,
        vector_store: VectorStore,
        embedder: Optional[SentenceEmbedder] = None,
    ) -> None:
        self.vector_store: VectorStore = vector_store
        self.embedder: SentenceEmbedder = embedder if embedder is not None else vector_store.embedder

    def compute_similarity_all(self, query_text: str) -> Dict[int, float]:
        """
        Computes cosine similarity between query vector and all document vectors in vector store.
        
        Returns:
            Dict[int, float]: Mapping of doc_id to cosine similarity score [0.0..1.0].
        """
        if not query_text or not isinstance(query_text, str) or not query_text.strip():
            return {}

        if self.vector_store.matrix is None or len(self.vector_store.matrix) == 0:
            return {}

        q_vec = self.embedder.embed_text(query_text)
        q_norm = np.linalg.norm(q_vec)

        if q_norm == 0.0:
            return {doc_id: 0.0 for doc_id in self.vector_store.doc_id_to_idx}

        # Matrix dot product (N, D) x (D,) -> (N,)
        matrix = self.vector_store.matrix
        doc_norms = np.linalg.norm(matrix, axis=1)
        doc_norms[doc_norms == 0.0] = 1.0

        similarities = np.dot(matrix, q_vec) / (doc_norms * q_norm)
        # Clip to valid [0.0, 1.0] range
        similarities = np.clip(similarities, 0.0, 1.0)

        results: Dict[int, float] = {}
        for idx, doc_id in self.vector_store.idx_to_doc_id.items():
            results[doc_id] = float(similarities[idx])

        return results

    def retrieve(self, query_text: str, top_k: int = 10) -> List[Tuple[int, float]]:
        """
        Retrieves top_k document IDs ranked by cosine similarity score.
        """
        scores = self.compute_similarity_all(query_text)
        sorted_pairs = sorted(scores.items(), key=lambda x: (-x[1], x[0]))
        return sorted_pairs[:top_k]
