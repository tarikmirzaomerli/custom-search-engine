from pathlib import Path
import pytest

from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.models.document import Document
from search_engine.pipeline.normalizer import NormalizerPipeline
from search_engine.pipeline.tokenizer import RegexTokenizer


def test_index_builder_with_sample_documents():
    doc1 = Document(
        doc_id=1,
        title="Doc 1",
        content="Binary search algorithm is fast."
    )
    doc2 = Document(
        doc_id=2,
        title="Doc 2",
        content="Search algorithms and data structures."
    )
    doc3 = Document(
        doc_id=3,
        title="Doc 3",
        content=""  # Empty document
    )

    builder = IndexBuilder()
    index = builder.build([doc1, doc2, doc3])

    # Empty document included in document_count (total 3)
    assert index.document_count() == 3

    # "binary" should occur only in doc 1
    pl_binary = index.get_postings("binary")
    assert pl_binary.document_frequency() == 1
    assert pl_binary[0].doc_id == 1

    # "search" occurs in doc 1 and doc 2 (DF=2)
    pl_search = index.get_postings("search")
    assert pl_search.document_frequency() == 2
    assert [p.doc_id for p in pl_search] == [1, 2]


test_positions_preserved_after_stopword_filter = None  # placeholder doc


def test_original_positions_preserved_after_normalization():
    # Raw text: "The binary search"
    # Token 0: "The" (pos=0)
    # Token 1: "binary" (pos=1)
    # Token 2: "search" (pos=2)
    # Stopword filter removes "The".
    # Remaining tokens must preserve original position: "binary" pos=1, "search" pos=2
    doc = Document(doc_id=10, title="Test", content="The binary search")
    builder = IndexBuilder()
    index = builder.build([doc])

    p_binary = index.get_postings("binary").get(10)
    p_search = index.get_postings("search").get(10)

    assert p_binary is not None and p_binary.positions == [1]
    assert p_search is not None and p_search.positions == [2]


def test_duplicate_document_indexing_error():
    doc1 = Document(doc_id=1, title="Test", content="Content")
    doc1_dup = Document(doc_id=1, title="Dup", content="Different content")

    builder = IndexBuilder()
    with pytest.raises(ValueError, match="DuplicateDocumentError"):
        builder.build([doc1, doc1_dup])


def test_index_builder_real_dataset():
    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)
    assert len(documents) == 39

    builder = IndexBuilder()
    index = builder.build(documents)

    assert index.document_count() == 39
    assert index.vocabulary_size() > 300
    assert index.total_token_count() == 1444  # Matches Phase 3 normalized token count!
