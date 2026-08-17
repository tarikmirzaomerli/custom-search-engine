from typing import Any, Dict, List

from search_engine.index.posting_list import PostingList


def union_posting_lists(term_postings_map: Dict[str, PostingList]) -> Dict[int, Dict[str, Any]]:
    """
    Computes the Union (OR query) of multiple PostingLists.
    
    Traverses postings across multiple terms and aggregates matching documents.
    
    Returns:
        Dict[int, Dict[str, Any]]: Mapping of doc_id -> {
            "matched_terms": List[str],
            "term_frequencies": Dict[str, int]
        }
    """
    doc_matches: Dict[int, Dict[str, Any]] = {}

    for term, posting_list in term_postings_map.items():
        if not posting_list:
            continue
        for posting in posting_list:
            doc_id = posting.doc_id
            if doc_id not in doc_matches:
                doc_matches[doc_id] = {
                    "matched_terms": [],
                    "term_frequencies": {},
                }
            doc_matches[doc_id]["matched_terms"].append(term)
            doc_matches[doc_id]["term_frequencies"][term] = posting.term_frequency

    return doc_matches
