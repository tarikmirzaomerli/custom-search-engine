from pathlib import Path
import pytest

from search_engine.ingestion.loader import DocumentLoader
from search_engine.models.document import Document


@pytest.fixture
def loader():
    return DocumentLoader()


@pytest.fixture
def sample_dataset_dir():
    return Path(__file__).parent.parent / "data" / "sample_documents"


def test_load_json_file(loader, sample_dataset_dir):
    json_path = sample_dataset_dir / "json" / "cs_concepts.json"
    docs = loader.load_file(json_path, doc_id=1)
    assert len(docs) > 30
    first_doc = docs[0]
    assert isinstance(first_doc, Document)
    assert first_doc.doc_id == 1
    assert "Binary Search" in first_doc.title
    assert first_doc.metadata["format"] == "json"


def test_load_markdown_file(loader, sample_dataset_dir):
    md_path = sample_dataset_dir / "markdown" / "algorithms.md"
    docs = loader.load_file(md_path, doc_id=100)
    assert len(docs) == 1
    doc = docs[0]
    assert doc.doc_id == 100
    assert doc.metadata["format"] == "markdown"
    assert "Greedy Algorithms" in doc.title or "Bellman-Ford" in doc.content


def test_load_txt_file(loader, sample_dataset_dir):
    txt_path = sample_dataset_dir / "txt" / "networking.txt"
    docs = loader.load_file(txt_path, doc_id=200)
    assert len(docs) == 1
    doc = docs[0]
    assert doc.doc_id == 200
    assert doc.metadata["format"] == "txt"
    assert "HTTP" in doc.content


def test_load_directory_batch(loader, sample_dataset_dir):
    loader.reset_counter(start_id=1)
    documents = loader.load_directory(sample_dataset_dir)
    assert len(documents) >= 38
    
    # Check that doc_ids are sequential from 1 to N
    doc_ids = [doc.doc_id for doc in documents]
    assert doc_ids == list(range(1, len(documents) + 1))


def test_load_unsupported_file(loader, tmp_path):
    unsupported_file = tmp_path / "data.csv"
    unsupported_file.write_text("col1,col2\nval1,val2")
    with pytest.raises(ValueError, match="Unsupported file format"):
        loader.load_file(unsupported_file)


def test_load_non_existent_file(loader):
    with pytest.raises(FileNotFoundError):
        loader.load_file("non_existent_file.txt")


def test_load_non_existent_directory(loader):
    with pytest.raises(NotADirectoryError):
        loader.load_directory("non_existent_folder")
