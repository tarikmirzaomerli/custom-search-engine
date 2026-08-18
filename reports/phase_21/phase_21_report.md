# Tarık Search Engine — Phase 21 Quality Recovery & Optimization Report

## 1. Executive Summary
Phase 21 establishes a benchmark-grounded adaptive ranking system (`quality_adaptive_ranker`) anchored on dense semantic cosine similarity with query-aware auxiliary signal refinement and safe fallback.

## 2. Benchmark Summary (11 Rankers)

| Ranker | P@1 | P@5 | Recall@5 | MRR | MAP | NDCG@5 | NDCG@10 | Cold Mean | Warm Mean |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **baseline** | 0.6400 | 0.2800 | 0.5367 | 0.7733 | 0.4678 | 0.7312 | 0.7504 | 15.80 ms | 16.19 ms |
| **tfidf** | 0.6000 | 0.2640 | 0.5133 | 0.7533 | 0.4378 | 0.7128 | 0.7297 | 16.24 ms | 16.49 ms |
| **bm25** | 0.6800 | 0.2080 | 0.4200 | 0.7633 | 0.4034 | 0.6717 | 0.7088 | 54.17 ms | 52.58 ms |
| **bm25+boost** | 0.7200 | 0.2160 | 0.4433 | 0.7783 | 0.4060 | 0.6847 | 0.7095 | 49.75 ms | 53.23 ms |
| **hybrid** | 0.8800 | 0.2560 | 0.5033 | 0.9040 | 0.4999 | 0.7926 | 0.8164 | 57.74 ms | 55.46 ms |
| **semantic** | 0.9200 | 0.2960 | 0.5967 | 0.9317 | 0.5543 | 0.8401 | 0.8720 | 36.67 ms | 20.29 ms |
| **semantic_hybrid** | 0.8800 | 0.2640 | 0.5233 | 0.9133 | 0.5076 | 0.8125 | 0.8285 | 107.55 ms | 108.89 ms |
| **semantic_hybrid_v2** | 0.9200 | 0.2800 | 0.5433 | 0.9300 | 0.5308 | 0.8315 | 0.8515 | 106.02 ms | 102.78 ms |
| **adaptive_semantic_hybrid** | 0.9200 | 0.2800 | 0.5433 | 0.9300 | 0.5308 | 0.8315 | 0.8515 | 103.57 ms | 107.11 ms |
| **phase20_ranker** | 0.8800 | 0.2720 | 0.5367 | 0.9050 | 0.5214 | 0.8074 | 0.8356 | 107.61 ms | 102.86 ms |
| **quality_adaptive_ranker** | 0.9200 | 0.2880 | 0.5767 | 0.9307 | 0.5351 | 0.8254 | 0.8576 | 99.79 ms | 101.17 ms |

## 3. Production Default Decision & Critical Rule Audit

- **Semantic Baseline**: P@1=0.9200, MRR=0.9317, MAP=0.5543, NDCG@5=0.8401
- **Quality Adaptive Ranker**: P@1=0.9200, MRR=0.9307, MAP=0.5351, NDCG@5=0.8254
- **Holdout Validation**: Best Ranker P@1=0.7500, NDCG@5=0.6931
- **Latency (P50/P95/P99)**: 95.94 ms / 122.77 ms / 141.12 ms

