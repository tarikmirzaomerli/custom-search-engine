from typing import List

from search_engine.index.posting_list import PostingList


def intersect_posting_lists(p1: PostingList, p2: PostingList) -> List[int]:
    """
    Computes the intersection of two PostingLists using the Two-Pointer (Merge Join) algorithm.
    
    Time Complexity: O(N + M) where N = len(p1) and M = len(p2).
    Requires both PostingLists to be sorted by doc_id in ascending order.
    
    Returns:
        List[int]: List of matching doc_ids present in BOTH posting lists (AND query).
    """
    result: List[int] = []
    if not p1 or not p2:
        return result

    i = 0
    j = 0
    n = len(p1)
    m = len(p2)

    while i < n and j < m:
        doc1 = p1[i].doc_id
        doc2 = p2[j].doc_id

        if doc1 == doc2:
            result.append(doc1)
            i += 1
            j += 1
        elif doc1 < doc2:
            i += 1
        else:
            j += 1

    return result
