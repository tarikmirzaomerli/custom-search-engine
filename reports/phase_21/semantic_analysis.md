# Phase 21 — Semantic Baseline Deep Analysis

## Why Does Pure Semantic Search Perform Superiorly?

1. **Dense Vector Representations Capture Conceptual Invariance**:
   The `all-MiniLM-L6-v2` transformer model projects queries and document summaries into a 384-dimensional dense metric space where cosine similarity directly measures semantic relatedness, unaffected by minor morphological or vocabulary mismatches.

2. **Vulnerability of Naive Linear Hybridization**:
   When lexical scores (BM25 / TF-IDF) and title signals are combined linearly ($S_{hybrid} = w_s S_{semantic} + w_l S_{lexical} + w_t S_{title}$), documents with accidental keyword or title token matches receive an additive boost that often eclipses semantically rich documents.

3. **Precision Preservation Principle**:
   For conceptual, comparative, and definitional queries, semantic similarity is the highest-fidelity signal. Lexical signals should only act as precision enhancers when semantic confidence is uncertain or when exact phrase/term matching is explicitly demanded (e.g. `exact_term` queries).
