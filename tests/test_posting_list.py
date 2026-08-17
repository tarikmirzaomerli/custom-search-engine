import pytest
from search_engine.index.intersection import intersect_posting_lists
from search_engine.index.posting_list import PostingList
from search_engine.models.posting import Posting


def test_posting_list_empty_initialization():
    pl = PostingList()
    assert pl.document_frequency() == 0
    assert pl.collection_frequency() == 0
    assert len(pl) == 0
    assert pl.to_list() == []


def test_first_posting_addition():
    pl = PostingList()
    pl.add(doc_id=1, position=3)
    assert pl.document_frequency() == 1
    assert pl.collection_frequency() == 1
    p = pl.get(1)
    assert p is not None
    assert p.doc_id == 1
    assert p.term_frequency == 1
    assert p.positions == [3]


def test_same_doc_id_multiple_additions():
    pl = PostingList()
    pl.add(doc_id=1, position=3)
    pl.add(doc_id=1, position=7)
    pl.add(doc_id=1, position=10)

    assert pl.document_frequency() == 1
    assert pl.collection_frequency() == 3
    p = pl.get(1)
    assert p is not None
    assert p.term_frequency == 3
    assert p.positions == [3, 7, 10]


def test_different_doc_ids_preserves_doc_id_sorting():
    pl = PostingList()
    pl.add(doc_id=5, position=2)
    pl.add(doc_id=1, position=0)
    pl.add(doc_id=10, position=4)

    assert pl.document_frequency() == 3
    assert pl.collection_frequency() == 3

    # Check DocID ascending order: 1, 5, 10
    doc_ids = [p.doc_id for p in pl]
    assert doc_ids == [1, 5, 10]


def test_posting_list_intersection():
    pl1 = PostingList()
    for d in [1, 3, 5, 8, 10]:
        pl1.add(d, 0)

    pl2 = PostingList()
    for d in [2, 3, 5, 7, 10]:
        pl2.add(d, 0)

    common_doc_ids = intersect_posting_lists(pl1, pl2)
    assert common_doc_ids == [3, 5, 10]
