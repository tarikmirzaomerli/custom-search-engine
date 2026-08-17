# Phase 19.1 Failure Analysis Report

- Total Failures (Top-1 Mismatch): `2`

## Category Distribution
- `candidate_recall_loss`: 1
- `query_understanding_error`: 0
- `query_expansion_error`: 0
- `title_boost_error`: 1
- `lexical_mismatch`: 0
- `semantic_mismatch`: 0
- `ranking_error`: 0
- `insufficient_signal`: 0

## Details
- Query: `graph traversal` (Type: `conceptual`)
  - Category: `title_boost_error`
  - Expected IDs: `[4, 37, 6, 7]` | Actual Top 5: `[299, 161, 36, 6, 47]`
- Query: `greedy algorithms` (Type: `conceptual`)
  - Category: `candidate_recall_loss`
  - Expected IDs: `[36, 4]` | Actual Top 5: `[52, 298, 40, 16, 214]`
