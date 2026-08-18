from pathlib import Path
from typing import Optional

from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore

_ENGINE_INSTANCE: Optional[SearchEngine] = None


def initialize_search_engine(dataset_dir: Optional[Path] = None) -> SearchEngine:
    """
    Initializes and indexes the document corpus ONCE at application startup.
    """
    global _ENGINE_INSTANCE
    if _ENGINE_INSTANCE is not None:
        return _ENGINE_INSTANCE

    if dataset_dir is None:
        dataset_dir = Path(__file__).parent.parent.parent.parent / "data" / "sample_documents"

    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    doc_store = DocumentStore()
    doc_store.add_batch(documents)

    builder = IndexBuilder()
    index = builder.build(documents)

    _ENGINE_INSTANCE = SearchEngine(index=index, doc_store=doc_store)
    # Pre-warm semantic embeddings model during app startup for sub-50ms initial latency
    if _ENGINE_INSTANCE.semantic_retriever:
        try:
            _ENGINE_INSTANCE.semantic_retriever.retrieve("warmup", top_k=1)
        except Exception:
            pass
    return _ENGINE_INSTANCE


def get_search_engine() -> SearchEngine:
    """
    FastAPI dependency injection provider for SearchEngine singleton.
    """
    global _ENGINE_INSTANCE
    if _ENGINE_INSTANCE is None:
        return initialize_search_engine()
    return _ENGINE_INSTANCE
