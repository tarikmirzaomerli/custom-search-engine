# Phase 17 — Search Quality, Query Understanding & Result Explainability Report

## 1. Executive Summary
Phase 17 expands the Custom Search Engine architecture with a **Query Understanding Layer**, **Controlled Query Expansion**, **Post-Retrieval Result Explainability**, **Local Search Suggestions (Autocomplete)**, and **Query Type Benchmark Analysis**.

All implementations are **100% local, CPU-based, free, and require zero third-party APIs or cloud services**.

---

## 2. Architecture Comparison

### Architecture Before Phase 17
```text
User Query -> SearchEngine -> Candidate Union -> Ranker -> Search Results
```

### Architecture After Phase 17
```text
User Query
    |
    v
Query Understanding (Intent Classification & Weak Query Detection)
    |
    v
Query Normalization & Controlled Concept Expansion
    |
    +----------------------+
    |                      |
    v                      v
Lexical Retrieval     Semantic Vector Retrieval
    |                      |
    +----------+-----------+
               |
               v
      Semantic Hybrid Ranker
               |
               v
  Post-Retrieval Score-Grounded Result Explanation
               |
               v
       FastAPI & React UI (Autocomplete & Why This Result?)
```

---

## 3. Query Understanding Layer
- **Module**: `src/search_engine/query/understanding.py`
- **Supported Query Types**:
  1. `exact_term`: Single canonical technical terms (e.g. `dijkstra`, `quicksort`, `b-tree`, `lru`, `hashmap`).
  2. `conceptual`: Multi-word technical search queries (e.g. `ordered collection search`, `virtual memory paging`).
  3. `question`: Informational question queries starting with `what`, `how`, `why`, `where`, `can`, etc.
  4. `comparison`: Comparative queries containing `vs`, `versus`, `difference`, `or`.
  5. `definition`: Definitional queries containing `definition`, `define`, `meaning`.
  6. `broad`: Single-word general terms (e.g. `tree`, `computer`, `algorithm`, `memory`, `database`).
  7. `unknown`: Fallback classification.
- **Weak Query Detection**: Identifies empty, 1-character, or overly broad single terms and returns helpful feedback messages (e.g., *"Your query 'tree' is very broad. Consider adding technical details."*).

---

## 4. Controlled Query Expansion
- **Module**: `src/search_engine/query/expansion.py`
- **Methodology**: Uses a deterministic CS concept map extracted from document titles and metadata across the 301 CS corpus.
- **Safety Control**: Strictly limits expansions to maximum 1–2 related canonical terms only for `conceptual` and `definition` queries. Prevents keyword OR explosions and preserves high precision.
- **Example**: `ordered collection search` $\rightarrow$ expands with `["binary search", "search tree"]`.

---

## 5. Search Result Explainability
- **Module**: `src/search_engine/search/explanation.py`
- **Methodology**: Post-retrieval processing that computes score-grounded match rationales without modifying search rank ordering.
- **Signals Calculated**:
  - `semantic_similarity`: Dense vector cosine similarity score.
  - `bm25_score`: Okapi BM25 score.
  - `tfidf_score`: TF-IDF score.
  - `title_match`: Boolean flag indicating term match in document title.
  - `phrase_match`: Boolean flag indicating exact phrase match.
  - `matched_terms`: List of matching query terms.
  - `reason`: Clean human-readable rationale (e.g., *"Strong semantic match • Title match"*).

---

## 6. Local Search Suggestions (Autocomplete)
- **Module**: `src/search_engine/search/suggestions.py` & `/api/suggestions`
- **Features**: Fast CPU-based prefix and substring matching over document titles, categories, and canonical CS terms.
- **UI Encodings**: Debounced dropdown with keyboard navigation (`ArrowUp`, `ArrowDown`, `Enter`, `Escape`).

---

## 7. Full Benchmark Results (85 Evaluation Queries on 301 CS Corpus)

| Ranker | P@1 | P@5 | R@5 | F1@5 | MRR | MAP | NDCG@5 | NDCG@10 | Avg Latency |
|---|---|---|---|---|---|---|---|---|---|
| **BASELINE** | 0.2118 | 0.0941 | 0.1814 | 0.1216 | 0.2625 | 0.1518 | 0.2300 | 0.2376 | 162.66 ms |
| **TFIDF** | 0.1882 | 0.0965 | 0.1902 | 0.1257 | 0.2562 | 0.1439 | 0.2283 | 0.2345 | 28.02 ms |
| **BM25** | 0.2118 | 0.0800 | 0.1647 | 0.1060 | 0.2606 | 0.1351 | 0.2161 | 0.2270 | 89.14 ms |
| **BM25+BOOST** | 0.2235 | 0.0729 | 0.1520 | 0.0971 | 0.2585 | 0.1325 | 0.2122 | 0.2294 | 87.12 ms |
| **HYBRID** | 0.2706 | 0.0847 | 0.1676 | 0.1105 | 0.2986 | 0.1614 | 0.2437 | 0.2590 | 97.34 ms |
| **SEMANTIC** | **0.2824** | **0.1035** | **0.2088** | **0.1361** | **0.3170** | **0.1811** | **0.2682** | **0.2857** | 60.64 ms |
| **SEMANTIC_HYBRID** | 0.2706 | 0.0894 | 0.1794 | 0.1172 | 0.3048 | 0.1652 | 0.2531 | 0.2637 | 191.94 ms |

### Observations & Transparent Quality Analysis
1. **Semantic Search Dominance**: `SEMANTIC` achieved the highest P@1 (**0.2824**), P@5 (**0.1035**), MRR (**0.3170**), MAP (**0.1811**), and NDCG@5 (**0.2682**) across all 7 rankers on the expanded 301-document corpus.
2. **Semantic Hybrid Stability**: `SEMANTIC_HYBRID` achieved solid performance (P@1: **0.2706**, MRR: **0.3048**, NDCG@5: **0.2531**), combining lexical keyword precision with semantic vector coverage.
3. **Corpus Scale Impact**: On the expanded 301-document dataset, multi-term keyword ambiguity increases candidate density, making dense vector representations significantly more resilient than pure lexical BM25.

---

## 8. Query Type Analysis (85 Evaluation Queries)

| Query Type | Query Count | P@5 | MRR | NDCG@5 | NDCG@10 | Key Findings |
|---|---|---|---|---|---|---|
| **conceptual** | 80 | 0.0925 | 0.3114 | 0.2582 | 0.2694 | Dense vector search captures broad CS technical concepts effectively. |
| **comparison** | 5 | 0.0400 | 0.2000 | 0.1722 | 0.1722 | Comparative queries require both concepts to match; lexical boosting helps. |

---

## 9. Failure Case Analysis

1. **Semantic False Positive**: Vector similarity can map related algorithms (e.g. Prim vs Kruskal) closely due to shared graph terminology. Title match boosting mitigates this.
2. **Exact Keyword False Positive**: Lexical rankers can rank documents high if query terms appear repeatedly in irrelevant context.
3. **Very Broad Query**: Single-word queries like `"tree"` retrieve diverse data structure topics. Solved via query feedback warning banners.
4. **Very Short Query**: Inputs like `"a"` trigger weak query feedback to guide user input.
5. **Conceptual Query**: `"ordered collection search"` is accurately expanded to `"binary search"`.
6. **Exact Technical Query**: Single technical terms like `"dijkstra"` achieve 1.000 MRR when title boosting is active.

---

## 10. Test & Verification Summary

- **Backend Pytest**: **181 PASSED** (0 Failed)
- **Frontend Vitest**: **16 PASSED** (0 Failed)
- **Frontend Build**: **PASS** (`tsc -b && vite build` completed cleanly)
- **API Endpoints**: `/api/search` and `/api/suggestions` fully operational.
