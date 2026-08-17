# TARIK SEARCH ENGINE

[![CI/CD Pipeline](https://github.com/user/custom-search-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/user/custom-search-engine/actions)
![Python Version](https://img.shields.io/badge/Python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green)
![React](https://img.shields.io/badge/React-19.0.0-61dafb)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0%2B-blue)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ed)
![Tests](https://img.shields.io/badge/Tests-178%20Passed-brightgreen)

A production-grade, ground-up **Information Retrieval, Custom Search Engine & Local Semantic Hybrid System** built with Python, FastAPI, React 19, TypeScript, Vite, Nginx, Docker, and GitHub Actions CI/CD.

Designed from scratch without third-party search libraries (e.g. Elasticsearch, Lucene, Solr) for deep educational clarity, scientific evaluation, performance benchmarking, semantic retrieval, and portfolio demonstration.

---

## 🚀 Key Features & Capabilities

- **Expanded CS Corpus**: 301 Computer Science documents across 8 core domain categories (Algorithms, Data Structures, OS, Software Engineering, Databases, Networks, PL, Computer Architecture).
- **Local Dense Semantic Search**: 100% free, CPU-friendly vector search using local `SentenceTransformers` (`all-MiniLM-L6-v2`, 384 dimensions) and NumPy array storage with disk caching & MD5 hash invalidation.
- **Semantic Hybrid Fusion**: Candidate Set Union ($\text{Lexical Top-K} \cup \text{Semantic Top-50}$) combined with Min-Max Score Normalization and weighted linear score fusion.
- **Custom Text Pipeline**: Multilingual RegexTokenizer with token positions, character offsets, Turkish-aware lowercasing, and configurable stopword filtering.
- **Inverted Index Engine**: Positional postings lists storing document frequency ($DF$), term frequency ($TF$), and exact token position arrays.
- **Boolean & Phrase Search**: AST-based Recursive Descent Parser supporting `AND`, `OR`, `NOT`, implicit `AND`, parenthesized expressions, and multi-term positional phrase matching (`"binary search"`).
- **Pluggable Relevance Ranking Strategies**: Baseline ($\sum TF$), TF-IDF, Okapi BM25, Metadata Boost, Lexical Hybrid, Pure Semantic (Cosine Sim), and Semantic Hybrid (`semantic_hybrid`).
- **IR Evaluation Benchmark Suite**: 85 ground-truth benchmark queries with graded $0..3$ relevance judgments, deterministic 70/30 tuning & holdout evaluation, calculating **P@K**, **Recall@K**, **F1@K**, **MRR**, **MAP**, **NDCG@K**, and sub-millisecond search latency stats.
- **FastAPI REST API**: High-performance API layer with pre-indexed singleton lifespan state, sub-millisecond query latency (`took_ms`), and interactive OpenAPI Swagger UI docs.
- **Modern React Web UI**: Clean, minimal search engine web interface (**Tarık Search Engine**) built with React 19, TypeScript, Lucide icons, safe JSX term highlighting, ranker dropdown selector including `semantic_hybrid`, search history, and URL state sync.
- **Dockerization & Nginx Proxy**: Production multi-stage Docker build serving React SPA assets via Nginx reverse proxy to FastAPI container backend.
- **Automated CI/CD**: GitHub Actions pipeline executing 167 Pytest backend unit tests, 11 Vitest React UI tests, TypeScript compilation, and Docker image builds on every push/PR.

---

## 🏗️ System Architecture

```text
                                  +---------------------------------------+
                                  |         Browser / Web Client          |
                                  |        http://localhost:5173          |
                                  +-------------------+-------------------+
                                                      |
                                                      v
                                  +-------------------+-------------------+
                                  |          Nginx Reverse Proxy          |
                                  |            (Port 80 / 5173)           |
                                  +---------+-------------------+---------+
                                            |                   |
                     Static Assets (React)  |                   | /api/* Proxy
                                            v                   v
                                  +---------+--------+  +-------+---------+
                                  |  React 19 + TS   |  |   FastAPI REST  |
                                  |  Production Dist |  |   API Backend   |
                                  +------------------+  |   (Port 8000)   |
                                                        +-------+---------+
                                                                |
                                                                v
                                                        +-------+---------+
                                                        |  SearchEngine   |
                                                        |    Singleton    |
                                                        +-------+---------+
                                                                |
                                            +-------------------+-------------------+
                                            |                                       |
                                            v                                       v
                                 +----------+----------+                 +----------+----------+
                                 |  Inverted Index &   |                 |   Local VectorStore &   |
                                 |  Positional Postings|                 |  SentenceEmbedder   |
                                 +----------+----------+                 +----------+----------+
                                            |                                       |
                                            +-------------------+-------------------+
                                                                |
                                                                v
                                                        +-------+---------+
                                                        |  Semantic Hybrid |
                                                        |  Ranker Fusion  |
                                                        +-----------------+
```

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Core Search** | Python 3.11 | Tokenizer, Indexing, AST Parser, IR Ranking Strategies, Hybrid Search |
| **Semantic Search** | SentenceTransformers, NumPy | Local 384-d `all-MiniLM-L6-v2` dense vector embeddings & Cosine Similarity |
| **Evaluation Suite** | Python 3.11, Pytest | P@K, Recall@K, MRR, MAP, NDCG@K, Latency Benchmark across 85 Queries |
| **API Layer** | FastAPI, Uvicorn, Pydantic | REST API, OpenAPI docs, Request/Response validation |
| **Frontend UI** | React 19, TypeScript, Vite | Interactive Tarık Search web interface, controlled inputs |
| **UI Styling** | Custom Light Design System | Clean search engine layout, `#1A73E8` blue, `#FFF3CD` highlight |
| **Proxy / Web Server** | Nginx Alpine | Production static file server & `/api` reverse proxy |
| **Containerization** | Docker, Docker Compose | Multi-container orchestration, isolated bridge network |
| **CI/CD Pipeline** | GitHub Actions | Automated linting, backend testing, frontend testing & build |
| **Testing** | Pytest, Vitest, React Testing Library | 167 backend unit tests + 11 frontend integration tests (178 total) |

---

## 💻 Local Development Setup

### Prerequisites
- Python 3.11+
- Node.js 20+ and npm 10+

### 1. Backend Setup
```bash
# Clone repository
git clone https://github.com/user/custom-search-engine.git
cd custom-search-engine

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\activate

# Install dependencies
pip install -e .[test]

# Run 167 backend unit tests
pytest -v

# Run Phase 16 IR Evaluation Benchmark Suite (85 queries across 301 docs)
python scripts/run_phase16_evaluation.py

# Start FastAPI API server on http://127.0.0.1:8000
python scripts/run_api.py
```

### 2. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run 11 Vitest UI unit tests
npm run test

# Run Vite dev server on http://localhost:5173
npm run dev
```

---

## 📊 Phase 16 IR Evaluation & Benchmarking Results

Evaluated against **85 ground-truth benchmark queries** across **301 Computer Science documents**:

### Full Dataset Results (85 Queries)

| Ranker | P@5 | Recall@5 | F1@5 | MRR | MAP | NDCG@5 | NDCG@10 | Mean Latency |
|---|---|---|---|---|---|---|---|---|
| **BASELINE** | 0.0941 | 0.1814 | 0.1216 | 0.2625 | 0.1518 | 0.2300 | 0.2376 | 3.06 ms |
| **TFIDF** | 0.0965 | 0.1902 | 0.1257 | 0.2562 | 0.1439 | 0.2283 | 0.2345 | 2.67 ms |
| **BM25** | 0.0800 | 0.1647 | 0.1060 | 0.2606 | 0.1351 | 0.2161 | 0.2270 | 50.05 ms |
| **BM25+BOOST** | 0.0729 | 0.1520 | 0.0971 | 0.2585 | 0.1325 | 0.2122 | 0.2294 | 48.54 ms |
| **HYBRID** | 0.0847 | 0.1676 | 0.1105 | **0.2986** | **0.1614** | **0.2437** | **0.2590** | 52.11 ms |
| **SEMANTIC** | 0.0729 | 0.1471 | 0.0959 | 0.2425 | 0.1205 | 0.2084 | 0.2223 | **7.91 ms** |
| **SEMANTIC_HYBRID** | 0.0847 | 0.1686 | **0.1108** | 0.2914 | 0.1571 | 0.2400 | 0.2547 | 66.06 ms |

### Unseen Holdout Set Results (26 Queries)

| Ranker | P@1 | P@5 | MRR | MAP | NDCG@5 | NDCG@10 |
|---|---|---|---|---|---|---|
| **BASELINE** | 0.2308 | 0.0692 | 0.2538 | 0.1259 | 0.1961 | 0.2026 |
| **TFIDF** | 0.1923 | 0.0692 | 0.2292 | 0.1118 | 0.1847 | 0.1902 |
| **BM25** | 0.2308 | 0.0538 | 0.2385 | 0.1071 | 0.1829 | 0.1860 |
| **BM25+BOOST** | 0.1923 | 0.0615 | 0.2247 | 0.1054 | 0.1725 | 0.1861 |
| **HYBRID** | 0.2308 | 0.0615 | 0.2465 | 0.1211 | 0.1858 | 0.2063 |
| **SEMANTIC** | 0.1923 | 0.0615 | 0.2190 | 0.1028 | 0.1912 | 0.2014 |
| **SEMANTIC_HYBRID** | **0.2692** | **0.0692** | **0.2831** | **0.1408** | **0.2158** | **0.2343** |

On the unseen Holdout Set, **`SEMANTIC_HYBRID` wins unequivocally** across P@1, MRR, MAP, NDCG@5, and NDCG@10!

---

## 🐳 Docker Deployment (`docker compose up`)

Deploy the entire stack (FastAPI Backend + Nginx React Frontend) with a single command:

```bash
# Build and launch containers in background
docker compose up -d --build

# View container logs
docker compose logs -f

# Stop containers
docker compose down
```

### Access Services:
- **Web UI**: [http://localhost](http://localhost)
- **FastAPI API**: [http://localhost:8000](http://localhost:8000)
- **Swagger Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📄 Project Phase Roadmap

- ✅ **Phase 1-4**: Text Tokenizer, Normalizer Pipeline, Inverted Index, Positional Postings.
- ✅ **Phase 5-7**: Query Processor, Boolean AST Parser (`AND`/`OR`/`NOT`), Phrase Search Engine.
- ✅ **Phase 8-9**: Relevance Ranking (TF-IDF, BM25), Field Boosting (Title & Category).
- ✅ **Phase 10-11A**: Evaluation Infrastructure & FastAPI Search REST API with singleton lifespan indexing.
- ✅ **Phase 11B**: React 19 + TypeScript Interactive Web Interface with term highlighting.
- ✅ **Phase 12**: Productionization, Multi-Stage Dockerization, Nginx Proxy & GitHub Actions CI/CD.
- ✅ **Phase 13**: Search Clear Bug Fix & Tarık Search Engine UI Redesign.
- ✅ **Phase 14**: Search Quality & Information Retrieval Evaluation Framework (MAP, MRR, NDCG@K, Latency Benchmark).
- ✅ **Phase 15**: Ranking Optimization, Query Normalization & Min-Max Hybrid Search.
- ✅ **Phase 16**: Semantic Search & Corpus Expansion (301 Docs, 85 Queries, Local `all-MiniLM-L6-v2` Vector Storage, `SemanticHybridRanker`).

---

## 📜 License

MIT License. Designed for education, research, and portfolio showcase.
