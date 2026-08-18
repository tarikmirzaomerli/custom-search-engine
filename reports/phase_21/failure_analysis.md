# Phase 21 — Detailed Failure Analysis

| Query ID | Query | Query Type | Relevant Doc IDs | Semantic Top 1 | Phase 20 Top 1 | V2 Top 1 | Failure Category | Root Cause |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `q06` | `database indexing b-tree` | `conceptual` | `[11, 20, 12, 22]` | `22` | `85` | `22` | `reranking_error` | Phase 20 reranker / lexical signals overrode true semantic winner (Doc #22) |
| `q09` | `graph traversal` | `conceptual` | `[4, 37, 6, 7]` | `161` | `161` | `299` | `semantic_mismatch` | All rankers selected #161 over expected [4, 37, 6, 7] |
| `q22` | `greedy algorithms` | `conceptual` | `[36, 4]` | `52` | `52` | `52` | `semantic_mismatch` | All rankers selected #52 over expected [36, 4] |
