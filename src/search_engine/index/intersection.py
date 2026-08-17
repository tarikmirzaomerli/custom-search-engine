from typing import Iterable, List, Set, Union

from search_engine.index.posting_list import PostingList


def intersect_posting_lists(p1: PostingList, p2: PostingList) -> List[int]:
    """
    Computes the intersection (AND) of two PostingLists using the Two-Pointer algorithm.
    
    Time Complexity: O(N + M).
    Returns a sorted list of doc_ids present in BOTH posting lists.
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


def union_posting_lists_sorted(p1: Union[PostingList, List[int]], p2: Union[PostingList, List[int]]) -> List[int]:
    """
    Computes the union (OR) of two sorted lists/PostingLists of doc_ids using Two-Pointer merge.
    
    Time Complexity: O(N + M).
    Returns a sorted list of unique doc_ids present in EITHER p1 OR p2.
    """
    ids1 = [p.doc_id for p in p1] if isinstance(p1, PostingList) else p1
    ids2 = [p.doc_id for p in p2] if isinstance(p2, PostingList) else p2

    result: List[int] = []
    i = 0
    j = 0
    n = len(ids1)
    m = len(ids2)

    while i < n and j < m:
        doc1 = ids1[i]
        doc2 = ids2[j]

        if doc1 == doc2:
            result.append(doc1)
            i += 1
            j += 1
        elif doc1 < doc2:
            result.append(doc1)
            i += 1
        else:
            result.append(doc2)
            j += 1

    while i < n:
        result.append(ids1[i])
        i += 1

    while j < m:
        result.append(ids2[j])
        j += 1

    return result


def difference_posting_lists(all_doc_ids: Iterable[int], p1: Union[PostingList, List[int]]) -> List[int]:
    """
    Computes the set difference (NOT) of all collection doc_ids minus p1 doc_ids using Two-Pointer algorithm.
    
    Time Complexity: O(N + M).
    Returns a sorted list of doc_ids present in all_doc_ids BUT NOT in p1.
    """
    sorted_all = sorted(list(all_doc_ids))
    ids1 = [p.doc_id for p in p1] if isinstance(p1, PostingList) else sorted(list(p1))

    result: List[int] = []
    i = 0
    j = 0
    n = len(sorted_all)
    m = len(ids1)

    while i < n and j < m:
        doc_all = sorted_all[i]
        doc1 = ids1[j]

        if doc_all == doc1:
            i += 1
            j += 1
        elif doc_all < doc1:
            result.append(doc_all)
            i += 1
        else:
            j += 1

    while i < n:
        result.append(sorted_all[i])
        i += 1

    return result
