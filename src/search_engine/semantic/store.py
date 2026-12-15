import hashlib
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import numpy as np

from search_engine.models.document import Document
from search_engine.semantic.embedder import SentenceEmbedder


class VectorStore:
    """
    Local NumPy-based Vector Storage and Embeddings Cache.
    
    Stores document vectors in memory and persists cache to disk.
    Automatically invalidates cache if document corpus changes.
    """

    def __init__(
        self,
        cache_dir: Optional[Path] = None,
        embedder: Optional[SentenceEmbedder] = None,
    ) -> None:
        self.cache_dir: Path = (
            cache_dir if cache_dir is not None else Path(__file__).parent.parent.parent.parent / "data"
        )
        self.embedder: SentenceEmbedder = embedder if embedder is not None else SentenceEmbedder()
        self.matrix: Optional[np.ndarray] = None
        self.doc_id_to_idx: Dict[int, int] = {}
        self.idx_to_doc_id: Dict[int, int] = {}
        self.corpus_hash: str = ""

    def _compute_corpus_hash(self, documents: List[Document]) -> str:
        """Computes deterministic MD5 hash of document IDs, titles, and content."""
        hasher = hashlib.md5()
        sorted_docs = sorted(documents, key=lambda d: d.doc_id)
        for doc in sorted_docs:
            hasher.update(str(doc.doc_id).encode("utf-8"))
            hasher.update(doc.title.encode("utf-8"))
            hasher.update(doc.content.encode("utf-8"))
        return hasher.hexdigest()

    def build_or_load(self, documents: List[Document], force_rebuild: bool = False) -> None:
        """
        Builds vectors for documents or loads from local disk cache if corpus hash matches.
        """
        if not documents:
            self.matrix = np.zeros((0, self.embedder.embedding_dim), dtype=np.float32)
            self.doc_id_to_idx = {}
            self.idx_to_doc_id = {}
            return

        current_hash = self._compute_corpus_hash(documents)
        cache_npy = self.cache_dir / "embeddings_cache.npy"
        cache_json = self.cache_dir / "embeddings_metadata.json"

        if not force_rebuild and cache_npy.exists() and cache_json.exists():
            try:
                with open(cache_json, "r", encoding="utf-8") as f:
                    metadata = json.load(f)

                if metadata.get("corpus_hash") == current_hash:
                    loaded_matrix = np.load(cache_npy)
                    if loaded_matrix.shape[1] == self.embedder.embedding_dim:
                        self.matrix = loaded_matrix
                        self.doc_id_to_idx = {int(k): v for k, v in metadata.get("doc_id_to_idx", {}).items()}
                        self.idx_to_doc_id = {v: k for k, v in self.doc_id_to_idx.items()}
                        self.corpus_hash = current_hash
                        return
            except Exception:
                # If cache loading fails, fallback to rebuilding
                pass

        # Rebuild embeddings
        sorted_docs = sorted(documents, key=lambda d: d.doc_id)
        texts = [f"{doc.title}. {doc.content}" for doc in sorted_docs]
        
        self.matrix = self.embedder.embed_batch(texts)
        self.doc_id_to_idx = {doc.doc_id: idx for idx, doc in enumerate(sorted_docs)}
        self.idx_to_doc_id = {idx: doc.doc_id for idx, doc in enumerate(sorted_docs)}
        self.corpus_hash = current_hash

        # Persist to disk cache
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            np.save(cache_npy, self.matrix)
            with open(cache_json, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "corpus_hash": current_hash,
                        "doc_count": len(documents),
                        "doc_id_to_idx": {str(k): v for k, v in self.doc_id_to_idx.items()},
                    },
                    f,
                    indent=2,
                )
        except Exception:
            # Ignore cache write errors
            pass

    def get_vector(self, doc_id: int) -> Optional[np.ndarray]:
        """Returns the embedding vector for a given doc_id."""
        if self.matrix is None or doc_id not in self.doc_id_to_idx:
            return None
        idx = self.doc_id_to_idx[doc_id]
        return self.matrix[idx]

    def add_document(self, doc: Document) -> None:
        """Incrementally embeds and appends a single Document to the in-memory vector matrix."""
        text = f"{doc.title}. {doc.content}"
        new_vec = self.embedder.embed_batch([text])

        if self.matrix is None or self.matrix.shape[0] == 0:
            self.matrix = new_vec
            self.doc_id_to_idx = {doc.doc_id: 0}
            self.idx_to_doc_id = {0: doc.doc_id}
        elif doc.doc_id in self.doc_id_to_idx:
            idx = self.doc_id_to_idx[doc.doc_id]
            self.matrix[idx] = new_vec[0]
        else:
            new_idx = self.matrix.shape[0]
            self.matrix = np.vstack([self.matrix, new_vec])
            self.doc_id_to_idx[doc.doc_id] = new_idx
            self.idx_to_doc_id[new_idx] = doc.doc_id
