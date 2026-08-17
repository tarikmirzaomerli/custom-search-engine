# Phase 18 — Failure Case Analysis Report

## Executive Summary
This report analyzes search ranking failures across the **85 ground-truth evaluation queries** evaluated on the **301 Computer Science document corpus**.

A query is flagged as a ranking failure if the ground-truth relevant document is not returned at **Rank 1** or within the **Top 5** results.

---

## 📊 Failure Category Breakdown

- **Total Evaluation Queries**: 85
- **Total Diagnostic Failures**: 62

| Failure Category | Count | Percentage | Description |
|---|---|---|---|
| **Semantic Mismatch** | 24 | 38.7% | Dense vector similarity retrieved a conceptually adjacent but irrelevant document. |
| **Lexical Mismatch** | 17 | 27.4% | High BM25 keyword matches present in irrelevant context. |
| **Title Mismatch** | 0 | 0.0% | Missing title signal for highly relevant target document. |
| **Query Ambiguity** | 0 | 0.0% | Single-word or broad queries (e.g., `tree`, `computer`). |
| **Comparison Failure** | 4 | 6.5% | Comparative queries (e.g. `bfs vs dfs`) requiring dual-entity retrieval. |
| **Insufficient Coverage** | 4 | 6.5% | Document corpus lacks a direct matching document. |
| **Ranking Weight Issue** | 7 | 11.3% | Relevant document present in Top 5 but pushed down by score weighting. |
| **Unknown** | 6 | 9.7% | Unclassified ranking variation. |

---

## 🔍 Detailed Representative Failure Cases

### Query: `graph traversal` (ID: q09)
- **Query Type**: `conceptual`
- **Category**: `ranking_weight_issue`
- **Expected Doc IDs**: `[4, 37, 6, 7]`
- **First Relevant Rank**: `3`
- **Top Returned Result**: `Graph Data Structure Representation` (Doc #299)
- **Top Score**: `0.8522`
- **Match Reason**: `Strong semantic match • Title match • Query terms (graph, traversal)`

### Query: `acid database transactions` (ID: q12)
- **Query Type**: `conceptual`
- **Category**: `ranking_weight_issue`
- **Expected Doc IDs**: `[20, 23]`
- **First Relevant Rank**: `2`
- **Top Returned Result**: `Database Deadlocks and Detection` (Doc #166)
- **Top Score**: `0.6948`
- **Match Reason**: `Strong semantic match • Title match • Query terms (database, transactions)`

### Query: `greedy algorithms` (ID: q22)
- **Query Type**: `conceptual`
- **Category**: `lexical_mismatch`
- **Expected Doc IDs**: `[36, 4]`
- **First Relevant Rank**: `None`
- **Top Returned Result**: `Greedy Choice Property and Algorithm Design` (Doc #52)
- **Top Score**: `0.9375`
- **Match Reason**: `Strong semantic match • Title match • Exact phrase match • Query terms (greedy, algorithms)`

### Query: `finding an item in an ordered collection` (ID: q26)
- **Query Type**: `conceptual`
- **Category**: `ranking_weight_issue`
- **Expected Doc IDs**: `[64, 1, 70]`
- **First Relevant Rank**: `4`
- **Top Returned Result**: `Skip List Probabilistic Search Structure` (Doc #89)
- **Top Score**: `0.6216`
- **Match Reason**: `Query terms (ordered)`

### Query: `communication protocol used for reliable byte streams` (ID: q27)
- **Query Type**: `conceptual`
- **Category**: `lexical_mismatch`
- **Expected Doc IDs**: `[154, 157, 142]`
- **First Relevant Rank**: `None`
- **Top Returned Result**: `TCP/IP Protocol Suite Architecture` (Doc #24)
- **Top Score**: `0.7944`
- **Match Reason**: `Strong semantic match • Title match • Query terms (protocol, reliable, byte)`

### Query: `memory abstraction that allows processes to use more address space` (ID: q28)
- **Query Type**: `conceptual`
- **Category**: `lexical_mismatch`
- **Expected Doc IDs**: `[272, 100, 102]`
- **First Relevant Rank**: `None`
- **Top Returned Result**: `Virtual Memory and Paging` (Doc #17)
- **Top Score**: `0.8150`
- **Match Reason**: `Strong semantic match • Title match • Query terms (memory, abstraction, address)`

### Query: `mapping domain names to IP addresses` (ID: q29)
- **Query Type**: `conceptual`
- **Category**: `lexical_mismatch`
- **Expected Doc IDs**: `[267, 148, 150]`
- **First Relevant Rank**: `None`
- **Top Returned Result**: `Domain Name System (DNS) Resolution Process` (Doc #25)
- **Top Score**: `0.8417`
- **Match Reason**: `Strong semantic match • Title match • Query terms (domain, names, ıp)`

### Query: `system call to clone a process` (ID: q30)
- **Query Type**: `conceptual`
- **Category**: `unknown`
- **Expected Doc IDs**: `[288, 88, 278]`
- **First Relevant Rank**: `None`
- **Top Returned Result**: `Fork Exec Process Creation in Unix` (Doc #144)
- **Top Score**: `0.7265`
- **Match Reason**: `Strong semantic match • Title match • Query terms (process)`

### Query: `space efficient probabilistic set membership test` (ID: q31)
- **Query Type**: `conceptual`
- **Category**: `lexical_mismatch`
- **Expected Doc IDs**: `[117, 118, 119]`
- **First Relevant Rank**: `None`
- **Top Returned Result**: `Bloom Filter Probabilistic Set Membership` (Doc #90)
- **Top Score**: `0.8733`
- **Match Reason**: `Strong semantic match • Title match • Query terms (space, efficient, probabilistic)`

### Query: `technique to eliminate redundant subproblem calculations` (ID: q32)
- **Query Type**: `conceptual`
- **Category**: `ranking_weight_issue`
- **Expected Doc IDs**: `[40, 28, 5]`
- **First Relevant Rank**: `3`
- **Top Returned Result**: `Backtracking Algorithmic Technique` (Doc #51)
- **Top Score**: `0.6912`
- **Match Reason**: `Title match • Query terms (technique)`

