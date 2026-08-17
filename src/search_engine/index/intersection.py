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


def intersect_positional(p1: PostingList, p2: PostingList, k: int = 1) -> List[int]:
    """
    Computes positional intersection of two PostingLists where term 2 occurs exactly k positions after term 1.
    
    Time Complexity: O(P1 + P2).
    Returns a sorted list of matching doc_ids.
    """
    result: List[int] = []
    if not p1 or not p2:
        return result

    i = 0
    j = 0
    n = len(p1)
    m = len(p2)

    while i < n and j < m:
        post1 = p1[i]
        post2 = p2[j]

        if post1.doc_id == post2.doc_id:
            pos1_list = post1.positions
            pos2_list = post2.positions
            
            p1_idx = 0
            p2_idx = 0
            len1 = len(pos1_list)
            len2 = len(pos2_list)
            match_found = False

            while p1_idx < len1 and p2_idx < len2:
                pos1_val = pos1_list[p1_idx]
                pos2_val = pos2_list[p2_idx]

                if pos2_val == pos1_val + k:
                    match_found = True
                    break
                elif pos2_val < pos1_val + k:
                    p2_idx += 1
                else:
                    p1_idx += 1

            if match_found:
                result.append(post1.doc_id)

            i += 1
            j += 1
        elif post1.doc_id < post2.doc_id:
            i += 1
        else:
            j += 1

    return result


def intersect_positional_multi(posting_lists: List[PostingList]) -> List[int]:
    """
    Computes positional intersection for a multi-term phrase (k terms in sequence).
    
    Returns a sorted list of doc_ids where term_i occurs at position p + i.
    Time Complexity: O(k * P_total).
    """
    if not posting_lists:
        return []

    if len(posting_lists) == 1:
        return [p.doc_id for p in posting_lists[0]]

    # Step 1: Find candidate doc_ids present in ALL posting lists using two-pointer intersection
    candidate_docs = intersect_posting_lists(posting_lists[0], posting_lists[1])
    for idx in range(2, len(posting_lists)):
        if not candidate_docs:
            break
        # Intersect current candidate doc_ids with posting_lists[idx]
        next_doc_ids = [p.doc_id for p in posting_lists[idx]]
        
        # Intersect two sorted lists
        res = []
        i = j = 0
        while i < len(candidate_docs) and j < len(next_doc_ids):
            if candidate_docs[i] == next_doc_ids[j]:
                res.append(candidate_docs[i])
                i += 1
                j += 1
            elif candidate_docs[i] < next_doc_ids[j]:
                i += 1
            else:
                j += 1
        candidate_docs = res

    if not candidate_docs:
        return []

    # Step 2: For each candidate doc_id, verify that positions form a continuous chain p, p+1, ..., p+k-1
    result: List[int] = []
    
    # Map doc_id -> list of positions for each term
    for doc_id in candidate_docs:
        term_positions = [
            posting_lists[term_idx].get(doc_id).positions
            for term_idx in range(len(posting_lists))
        ]

        p0_positions = term_positions[0]
        chain_found = False

        for start_pos in p0_positions:
            match_all = True
            for offset in range(1, len(posting_lists)):
                target_pos = start_pos + offset
                # Fast set/list check
                if target_pos not in term_positions[offset]:
                    match_all = False
                    break
            if match_all:
                chain_found = True
                break

        if chain_found:
            result.append(doc_id)

    return result
