# TARIK SEARCH ENGINE

[![CI/CD Pipeline](https://github.com/user/custom-search-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/user/custom-search-engine/actions)
![Python Version](https://img.shields.io/badge/Python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green)
![React](https://img.shields.io/badge/React-19.0.0-61dafb)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0%2B-blue)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ed)
![Tests](https://img.shields.io/badge/Tests-197%20Passed-brightgreen)

A production-grade, ground-up **Information Retrieval, Custom Search Engine & Local Semantic Hybrid System** with **Query Understanding & Result Explainability**, built with Python, FastAPI, React 19, TypeScript, Vite, Nginx, Docker, and GitHub Actions CI/CD.

Designed from scratch without third-party search libraries (e.g. Elasticsearch, Lucene, Solr) for deep educational clarity, scientific evaluation, performance benchmarking, semantic retrieval, and portfolio demonstration.

---

## 🚀 Key Features & Capabilities

- **Query Understanding Layer**: Deterministic CPU-based intent classification (`exact_term`, `conceptual`, `question`, `comparison`, `definition`, `broad`, `unknown`) and weak query feedback warnings.
- **Controlled Query Expansion**: Deterministic concept expansion mapping high-level CS concepts to canonical technical terms without keyword OR explosions.
- **Search Result Explainability**: Real mathematical score breakdowns (`semantic_similarity`, `bm25_score`, `tfidf_score`, `title_match`, `phrase_match`) and score-grounded match rationale for every result item.
- **Local Search Suggestions**: Fast, local CPU-based prefix & substring autocomplete search suggestions over 301 CS documents (`/api/suggestions`).
- **Expanded CS Corpus**: 301 Computer Science documents across 8 core domain categories (Algorithms, Data Structures, OS, Software Engineering, Databases, Networks, PL, Computer Architecture).
- **Local Dense Semantic Search**: 100% free, CPU-friendly vector search using local `SentenceTransformers` (`all-MiniLM-L6-v2`, 384 dimensions) and NumPy array storage with disk caching & MD5 hash invalidation.
- **Semantic Hybrid Fusion**: Candidate Set Union ($\text{Lexical Top-K} \cup \text{Semantic Top-50}$) combined with Min-Max Score Normalization and weighted linear score fusion.
- **Custom Text Pipeline**: Multilingual RegexTokenizer with token positions, character offsets, Turkish-aware lowercasing, and configurable stopword filtering.
- **Inverted Index Engine**: Positional postings lists storing document frequency ($DF$), term frequency ($TF$), and exact token position arrays.
- **Boolean & Phrase Search**: AST-based Recursive Descent Parser supporting `AND`, `OR`, `NOT`, implicit `AND`, parenthesized expressions, and multi-term positional phrase matching (`"binary search"`).
- **Pluggable Relevance Ranking Strategies**: Baseline ($\sum TF$), TF-IDF, Okapi BM25, Metadata Boost, Lexical Hybrid, Pure Semantic (Cosine Sim), and Semantic Hybrid (`semantic_hybrid`).
- **IR Evaluation Benchmark Suite**: 85 ground-truth benchmark queries with graded $0..3$ relevance judgments, deterministic query-type breakdown, calculating **P@K**, **Recall@K**, **F1@K**, **MRR**, **MAP**, **NDCG@K**, and latency stats.
- **FastAPI REST API**: High-performance API layer with pre-indexed singleton lifespan state, query analysis, explanations, suggestions, sub-millisecond query latency (`took_ms`), and interactive OpenAPI Swagger UI docs.
- **Modern React Web UI**: Clean, minimal search engine web interface (**Tarık Search Engine**) built with React 19, TypeScript, Lucide icons, autocomplete suggestions dropdown, collapsible "Why this result?" match explanation panels, weak query feedback banners, ranker selector, search history, and URL state sync.
- **Dockerization & Nginx Proxy**: Production multi-stage Docker build serving React SPA assets via Nginx reverse proxy to FastAPI container backend.
- **Automated CI/CD**: GitHub Actions pipeline executing 181 Pytest backend unit tests, 16 Vitest React UI tests, TypeScript compilation, and Docker image builds on every push/PR.

---

## 🏗️ System Architecture

```text
User Query
    |
    v
Query Understanding (Intent & Type Classification)
    |
    v
Query Normalization & Controlled Expansion
    |
    +----------------------+
    |                      |
    v                      v
Lexical Retrieval     Semantic Retrieval
    |                      |
    +----------+-----------+
               |
               v
      Semantic Hybrid Ranker
               |
               v
  Post-Retrieval Result Explanation (Real Scores)
               |
               v
       FastAPI & React UI
```

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Core Search** | Python 3.11 | Tokenizer, Indexing, AST Parser, IR Ranking Strategies, Hybrid Search |
| **Query Understanding** | Python 3.11 | Intent classification, Weak query detection, Controlled Expansion |
| **Explainability** | Python 3.11 | Score-grounded post-retrieval match rationale generation |
| **Semantic Search** | SentenceTransformers, NumPy | Local 384-d `all-MiniLM-L6-v2` dense vector embeddings & Cosine Similarity |
| **Evaluation Suite** | Python 3.11, Pytest | P@K, Recall@K, MRR, MAP, NDCG@K, Query Type Analysis across 85 Queries |
| **API Layer** | FastAPI, Uvicorn, Pydantic | REST API (`/api/search`, `/api/suggestions`), OpenAPI docs |
| **Frontend UI** | React 19, TypeScript, Vite | Interactive Tarık Search web interface, suggestions, explanation accordions |
| **UI Styling** | Custom Design System | Clean search engine layout, `#1A73E8` blue, `#FEF7E0` feedback banner |
| **Proxy / Web Server** | Nginx Alpine | Production static file server & `/api` reverse proxy |
| **Containerization** | Docker, Docker Compose | Multi-container orchestration, isolated bridge network |
| **CI/CD Pipeline** | GitHub Actions | Automated linting, backend testing, frontend testing & build |
| **Testing** | Pytest, Vitest, React Testing Library | 181 backend unit tests + 16 frontend integration tests (197 total) |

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

# Run 181 backend unit tests
pytest -v

# Run Phase 17 IR Evaluation & Query Type Benchmark Suite
python scripts/run_phase17_evaluation.py

# Start FastAPI API server on http://127.0.0.1:8000
python scripts/run_api.py
```

### 2. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run 16 Vitest UI unit tests
npm run test

# Run Vite dev server on http://localhost:5173
npm run dev
```

---

## 🐳 Docker Deployment (`docker compose up`)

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
- ✅ **Phase 17**: Search Quality, Query Understanding, Controlled Expansion, Post-Retrieval Result Explainability, Search Suggestions & Query Type Analysis.

---

## 📜 License

MIT License. Designed for education, research, and portfolio showcase.
