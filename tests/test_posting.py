import pytest
from search_engine.models.posting import Posting


def test_valid_posting_creation():
    p = Posting(doc_id=1, term_frequency=3, positions=[2, 7, 15])
    assert p.doc_id == 1
    assert p.term_frequency == 3
    assert p.positions == [2, 7, 15]


def test_invalid_doc_id():
    with pytest.raises(ValueError, match="positive integer"):
        Posting(doc_id=0, term_frequency=1, positions=[0])

    with pytest.raises(ValueError, match="positive integer"):
        Posting(doc_id=-5, term_frequency=1, positions=[0])


def test_invalid_term_frequency():
    with pytest.raises(ValueError, match="positive integer"):
        Posting(doc_id=1, term_frequency=0, positions=[])


def test_positions_and_tf_mismatch():
    # TF=3 but positions has 2 items -> Must raise ValueError
    with pytest.raises(ValueError, match="Inconsistent term_frequency"):
        Posting(doc_id=1, term_frequency=3, positions=[2, 7])


def test_unsorted_positions_in_posting():
    with pytest.raises(ValueError, match="ascending order"):
        Posting(doc_id=1, term_frequency=2, positions=[10, 5])


def test_add_position_to_posting():
    p = Posting(doc_id=5, term_frequency=1, positions=[2])
    p.add_position(8)
    assert p.term_frequency == 2
    assert p.positions == [2, 8]

    with pytest.raises(ValueError, match="cannot be less than last position"):
        p.add_position(3)
